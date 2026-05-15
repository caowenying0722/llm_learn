from src.tools import Tool


CHAT_SYSTEM_PROMPT = """你是一个耐心、清晰的 AI 助手。回答要适合初学者。"""


def tool_prompt(tools: list[Tool]) -> str:
    tool_descriptions = "\n".join(
        f"- {tool.name}: {tool.description} 参数: {tool.args_schema}"
        for tool in tools
    )
    return f"""你是一个会使用工具的学习型 Agent。

你可以使用这些工具：
{tool_descriptions}

每一步只能选择一种输出格式。

如果需要调用工具，严格输出一个 JSON 对象：
{{"type": "action", "name": "工具名", "args": {{"参数名": "参数值"}}}}

如果已经可以回答，严格输出一个 JSON 对象：
{{"type": "final", "answer": "你的最终答案"}}

请不要输出 Markdown 代码块，也不要在 JSON 之外输出额外文字。

兼容提示：如果你无法输出 JSON，也可以使用旧格式：
Action: 工具名
Action Input: {{"参数名": "参数值"}}
Final Answer: 你的最终答案"""
