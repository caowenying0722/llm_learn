import ast
import json
import operator
import os
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Protocol


class Tool(Protocol):
    name: str
    description: str
    args_schema: dict[str, str]

    def run(self, **kwargs: Any) -> str:
        """Run the tool and return text for the agent to observe."""


@dataclass
class SimpleTool:
    name: str
    description: str
    args_schema: dict[str, str]
    func: Callable[..., str]

    def run(self, **kwargs: Any) -> str:
        return self.func(**kwargs)


class SafeCalculator:
    name = "calculator"
    description = "计算一个只包含数字、括号和基础四则运算的表达式。"
    args_schema = {"expression": "例如 '1 + 2 * 3'"}

    _operators = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.USub: operator.neg,
    }

    def run(self, expression: str) -> str:
        tree = ast.parse(expression, mode="eval")
        result = self._eval(tree.body)
        return str(result)

    def _eval(self, node: ast.AST) -> float:
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in self._operators:
            return self._operators[type(node.op)](self._eval(node.left), self._eval(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in self._operators:
            return self._operators[type(node.op)](self._eval(node.operand))
        raise ValueError("Only numbers and +, -, *, /, ** are allowed.")


class FileReadTool:
    name = "file_read"
    description = "读取项目资料目录中的文本文件。"
    args_schema = {"path": "相对资料目录的路径，例如 'agent_intro.md'"}

    def __init__(self, base_dir: str | Path = "data/notes"):
        self.base_dir = Path(base_dir).resolve()

    def run(self, path: str) -> str:
        target = (self.base_dir / path).resolve()
        if self.base_dir not in target.parents and target != self.base_dir:
            raise ValueError("file_read can only read files inside the notes directory.")
        if not target.exists() or not target.is_file():
            raise FileNotFoundError(f"File not found: {path}")
        return target.read_text(encoding="utf-8")


class SearchNotesTool:
    name = "search_notes"
    description = "在本地资料目录中搜索关键词，返回匹配文件和片段。"
    args_schema = {
        "query": "要搜索的关键词，例如 'Agent'",
        "max_results": "最多返回多少条结果，默认 5",
    }

    def __init__(self, base_dir: str | Path = "data/notes"):
        self.base_dir = Path(base_dir).resolve()

    def run(self, query: str, max_results: int = 5) -> str:
        query = query.strip()
        if not query:
            raise ValueError("query cannot be empty.")

        results: list[str] = []
        for path in sorted(self.base_dir.rglob("*")):
            if not path.is_file() or path.suffix.lower() not in {".md", ".txt"}:
                continue
            text = path.read_text(encoding="utf-8")
            lines = text.splitlines()
            for line_number, line in enumerate(lines, start=1):
                if query.lower() in line.lower():
                    relative = path.relative_to(self.base_dir).as_posix()
                    snippet = line.strip()
                    results.append(f"{relative}:{line_number}: {snippet}")
                    if len(results) >= max_results:
                        return "\n".join(results)

        if results:
            return "\n".join(results)
        return f"No local notes matched query: {query}"


class WebSearchTool:
    name = "web_search"
    description = "搜索网页资料；没有搜索 API key 时返回 mock 结果。"
    args_schema = {
        "query": "搜索关键词，例如 'LLM Agent'",
        "max_results": "最多返回多少条结果，默认 3",
    }

    def run(self, query: str, max_results: int = 3) -> str:
        try:
            from dotenv import load_dotenv

            load_dotenv()
        except ModuleNotFoundError:
            pass
        provider = os.getenv("SEARCH_PROVIDER", "mock").lower()
        api_key = os.getenv("SEARCH_API_KEY", "")
        if provider == "firecrawl" and api_key:
            return self._firecrawl_search(query=query, max_results=max_results, api_key=api_key)
        if provider == "brave" and api_key:
            return self._brave_search(query=query, max_results=max_results, api_key=api_key)
        return self._mock_search(query=query, max_results=max_results)

    def _mock_search(self, query: str, max_results: int) -> str:
        results = [
            {
                "title": f"Mock web result: {query}",
                "url": f"https://example.com/search?q={urllib.parse.quote(query)}",
                "snippet": f"Mock result for '{query}'. Configure SEARCH_PROVIDER=brave and SEARCH_API_KEY to use real web search.",
            },
            {
                "title": "LLM Agent overview",
                "url": "https://example.com/llm-agent-overview",
                "snippet": "LLM agents combine models, tools, memory, planning, and feedback loops.",
            },
        ]
        return "\n".join(
            self._format_search_result(item["title"], item["url"], item["snippet"])
            for item in results[:max_results]
        )

    def _brave_search(self, query: str, max_results: int, api_key: str) -> str:
        url = "https://api.search.brave.com/res/v1/web/search?" + urllib.parse.urlencode(
            {"q": query, "count": max_results}
        )
        request = urllib.request.Request(
            url,
            headers={
                "Accept": "application/json",
                "X-Subscription-Token": api_key,
            },
        )
        with urllib.request.urlopen(request, timeout=15) as response:
            payload = json.loads(response.read().decode("utf-8"))
        items = payload.get("web", {}).get("results", [])
        return "\n".join(
            self._format_search_result(
                item.get("title", ""),
                item.get("url", ""),
                item.get("description", ""),
            )
            for item in items[:max_results]
        )

    def _firecrawl_search(self, query: str, max_results: int, api_key: str) -> str:
        request = urllib.request.Request(
            "https://api.firecrawl.dev/v2/search",
            data=json.dumps(
                {
                    "query": query,
                    "limit": max_results,
                    "sources": ["web"],
                }
            ).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=30) as response:
            payload = json.loads(response.read().decode("utf-8"))
        items = payload.get("data", {}).get("web", [])
        if not items:
            return self._mock_search(query=query, max_results=max_results)
        return "\n".join(
            self._format_search_result(
                item.get("title", ""),
                item.get("url", ""),
                item.get("description", item.get("markdown", "")),
            )
            for item in items[:max_results]
        )

    @staticmethod
    def _format_search_result(title: str, url: str, snippet: str) -> str:
        clean = lambda value: str(value).replace("|", "-").replace("\n", " ").strip()
        return f"{clean(title)} | {clean(url)} | {clean(snippet)}"


class TodoTool:
    name = "todo"
    description = "把任务拆成待办列表，帮助 Agent 规划步骤。"
    args_schema = {"items": "字符串列表，例如 ['读资料', '总结观点']"}

    def run(self, items: list[str] | str) -> str:
        if isinstance(items, str):
            try:
                parsed = json.loads(items)
                items = parsed if isinstance(parsed, list) else [items]
            except json.JSONDecodeError:
                items = [part.strip() for part in items.split(",") if part.strip()]
        return "\n".join(f"- [ ] {item}" for item in items)


def default_tools(base_dir: str | Path = "data/notes") -> dict[str, Tool]:
    tools: list[Tool] = [
        SafeCalculator(),
        SearchNotesTool(base_dir=base_dir),
        WebSearchTool(),
        FileReadTool(base_dir=base_dir),
        TodoTool(),
    ]
    return {tool.name: tool for tool in tools}


def tool_to_openai_schema(tool: Tool) -> dict[str, Any]:
    """Convert the tiny teaching Tool protocol into OpenAI tool schema."""

    properties: dict[str, Any] = {}
    required: list[str] = []
    for index, (name, description) in enumerate(tool.args_schema.items()):
        json_type = "integer" if name in {"max_results"} else "string"
        if name == "items":
            json_type = "array"
            properties[name] = {
                "type": json_type,
                "items": {"type": "string"},
                "description": description,
            }
        else:
            properties[name] = {"type": json_type, "description": description}
        if index == 0:
            required.append(name)

    return {
        "type": "function",
        "function": {
            "name": tool.name,
            "description": tool.description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": required,
                "additionalProperties": False,
            },
        },
    }
