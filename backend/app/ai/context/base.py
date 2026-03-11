from typing import Any

from app.ai.schema import AgentMessage


class Context:
    def __init__(self, messages: list[AgentMessage] | None = None):
        self.messages = messages or []

    def get_openai_messages(self) -> list[dict[str, Any]]:
        return [msg.to_dict() for msg in self.messages]