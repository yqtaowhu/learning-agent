"""WebSocket event types for chat."""

from typing import Any


class ServerEvent:
    """Base class for server-to-client WebSocket events."""

    def __init__(self, event_type: str, **data: Any):
        self.type = event_type
        self.data = data

    def to_dict(self) -> dict[str, Any]:
        return {"type": self.type, **self.data}

    @staticmethod
    def thinking(content: str) -> dict[str, Any]:
        return {"type": "thinking", "content": content}

    @staticmethod
    def tool_call(tool: str, tool_input: dict, tool_id: str) -> dict[str, Any]:
        return {"type": "tool_call", "tool": tool, "input": tool_input, "id": tool_id}

    @staticmethod
    def tool_result(tool: str, output: str, tool_id: str) -> dict[str, Any]:
        return {"type": "tool_result", "tool": tool, "output": output, "id": tool_id}

    @staticmethod
    def assistant(content: str) -> dict[str, Any]:
        return {"type": "assistant", "content": content}

    @staticmethod
    def error(message: str) -> dict[str, Any]:
        return {"type": "error", "message": message}

    @staticmethod
    def done() -> dict[str, Any]:
        return {"type": "done"}
