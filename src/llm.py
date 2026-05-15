import os
from dataclasses import dataclass
from typing import Any
from typing import Protocol

from src.messages import Message


class LLMClient(Protocol):
    def complete(self, messages: list[Message]) -> str:
        """Return the assistant's next message."""


@dataclass
class NativeToolCall:
    id: str
    name: str
    args: dict[str, Any]


@dataclass
class NativeLLMResponse:
    content: str
    tool_calls: list[NativeToolCall]
    raw_message: dict[str, Any] | None = None


class NativeLLMClient(Protocol):
    def complete_with_tools(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]],
    ) -> NativeLLMResponse:
        """Return assistant text plus native tool calls."""


class MockLLM:
    """A deterministic LLM for learning and tests.

    Provide a list of responses. Each call to complete returns the next item.
    When the script is exhausted, the final item is repeated.
    """

    def __init__(self, responses: list[str] | None = None):
        self.responses = responses or [
            "Final Answer: 你好！我是一个 Mock 模型，不需要 API key 也能运行。"
        ]
        self.calls: list[list[Message]] = []
        self._index = 0

    def complete(self, messages: list[Message]) -> str:
        self.calls.append(messages)
        if self._index < len(self.responses):
            response = self.responses[self._index]
            self._index += 1
            return response
        return self.responses[-1]


class MockNativeLLM:
    """Deterministic native tool-calling model for tests and examples."""

    def __init__(self, responses: list[NativeLLMResponse]):
        self.responses = responses
        self.calls: list[dict[str, Any]] = []
        self._index = 0

    def complete_with_tools(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]],
    ) -> NativeLLMResponse:
        self.calls.append({"messages": messages, "tools": tools})
        if self._index < len(self.responses):
            response = self.responses[self._index]
            self._index += 1
            return response
        return self.responses[-1]


class OpenAILLM:
    """Small wrapper around the OpenAI chat completions API."""

    def __init__(self, model: str | None = None, api_key: str | None = None):
        try:
            from dotenv import load_dotenv

            load_dotenv()
        except ModuleNotFoundError:
            pass
        self.model = model or os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.base_url = os.getenv("OPENAI_BASE_URL")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY is missing. Copy .env.example to .env and fill it in.")

        from openai import OpenAI

        self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)

    def complete(self, messages: list[Message]) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[message.to_openai() for message in messages],
        )
        return response.choices[0].message.content or ""

    def complete_with_tools(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]],
    ) -> NativeLLMResponse:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            tools=tools,
            tool_choice="auto",
        )
        message = response.choices[0].message
        tool_calls: list[NativeToolCall] = []
        for call in message.tool_calls or []:
            try:
                args = json_loads_dict(call.function.arguments)
            except ValueError:
                args = {}
            tool_calls.append(
                NativeToolCall(
                    id=call.id,
                    name=call.function.name,
                    args=args,
                )
            )
        return NativeLLMResponse(
            content=message.content or "",
            tool_calls=tool_calls,
            raw_message=message.model_dump(),
        )


def json_loads_dict(raw: str) -> dict[str, Any]:
    import json

    parsed = json.loads(raw or "{}")
    if not isinstance(parsed, dict):
        raise ValueError("Expected JSON object.")
    return parsed
