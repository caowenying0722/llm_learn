import json
from pathlib import Path

from src.llm import LLMClient
from src.messages import Message


class Memory:
    """JSON-backed memory with short-term messages and long-term notes."""

    def __init__(self, path: str | Path | None = None):
        self.path = Path(path) if path else None
        self.messages: list[Message] = []
        self.facts: list[str] = []
        self.summary: str = ""
        if self.path and self.path.exists():
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            if isinstance(raw, list):
                self.messages = [Message(**item) for item in raw]
            else:
                self.messages = [Message(**item) for item in raw.get("messages", [])]
                self.facts = list(raw.get("facts", []))
                self.summary = raw.get("summary", "")

    def add(self, role: str, content: str) -> None:
        self.messages.append(Message(role=role, content=content))  # type: ignore[arg-type]
        self.save()

    def recent(self, n: int) -> list[Message]:
        if n <= 0:
            return []
        return self.messages[-n:]

    def add_fact(self, fact: str) -> None:
        fact = fact.strip()
        if fact and fact not in self.facts:
            self.facts.append(fact)
            self.save()

    def set_summary(self, summary: str) -> None:
        self.summary = summary.strip()
        self.save()

    def context_text(self, recent_n: int = 6) -> str:
        parts: list[str] = []
        if self.summary:
            parts.append(f"Summary:\n{self.summary}")
        if self.facts:
            facts = "\n".join(f"- {fact}" for fact in self.facts)
            parts.append(f"Long-term facts:\n{facts}")
        recent_messages = self.recent(recent_n)
        if recent_messages:
            lines = [f"{message.role}: {message.content}" for message in recent_messages]
            parts.append("Recent messages:\n" + "\n".join(lines))
        return "\n\n".join(parts)

    def summarize(self, llm: LLMClient, keep_recent: int = 4) -> str:
        """Summarize older messages and keep only the most recent messages."""

        if len(self.messages) <= keep_recent:
            return self.summary

        older_messages = self.messages[:-keep_recent]
        recent_messages = self.messages[-keep_recent:]
        transcript = "\n".join(
            f"{message.role}: {message.content}" for message in older_messages
        )
        previous_summary = self.summary or "无"
        prompt = (
            "请把以下旧对话压缩成一段简洁摘要，保留用户目标、关键事实、已完成事项和未解决问题。\n"
            f"已有摘要：{previous_summary}\n\n"
            f"旧对话：\n{transcript}"
        )
        new_summary = llm.complete(
            [
                Message(role="system", content="你是一个对话摘要器，只输出摘要正文。"),
                Message(role="user", content=prompt),
            ]
        ).strip()
        self.summary = new_summary
        self.messages = recent_messages
        self.save()
        return self.summary

    def save(self) -> None:
        if not self.path:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        data = {
            "messages": [message.__dict__ for message in self.messages],
            "facts": self.facts,
            "summary": self.summary,
        }
        self.path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
