from dataclasses import dataclass
from typing import Literal


Role = Literal["system", "user", "assistant", "tool"]


@dataclass
class Message:
    role: Role
    content: str

    def to_openai(self) -> dict[str, str]:
        if self.role == "tool":
            return {"role": "user", "content": self.content}
        return {"role": self.role, "content": self.content}


def system(content: str) -> Message:
    return Message(role="system", content=content)


def user(content: str) -> Message:
    return Message(role="user", content=content)


def assistant(content: str) -> Message:
    return Message(role="assistant", content=content)


def tool(content: str) -> Message:
    return Message(role="tool", content=content)
