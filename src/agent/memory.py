"""Memory system for the agent."""

import json
import os
from pathlib import Path
from typing import Any


class ShortTermMemory:
    """Stores conversation history within a session."""

    def __init__(self):
        self.messages: list[dict[str, str]] = []

    def add_user_message(self, content: str) -> None:
        """Add a user message to history."""
        self.messages.append({"role": "user", "content": content})

    def add_assistant_message(self, content: str) -> None:
        """Add an assistant message to history."""
        self.messages.append({"role": "assistant", "content": content})

    def add_tool_result(self, tool_name: str, tool_input: dict, result: str) -> None:
        """Add a tool use and its result to history."""
        self.messages.append({
            "role": "user",
            "content": f"<tool_use>\n<tool name=\"{tool_name}\">\n<input>{json.dumps(tool_input)}</input>\n</tool>\n<output>{result}</output>\n</tool_use>"
        })

    def get_messages(self) -> list[dict[str, str]]:
        """Get all messages."""
        return self.messages

    def clear(self) -> None:
        """Clear all messages."""
        self.messages = []


class LongTermMemory:
    """Persistent storage for important information."""

    def __init__(self, storage_path: str | None = None):
        if storage_path is None:
            home = Path.home()
            self.storage_path = home / ".learning_agent" / "memory.json"
        else:
            self.storage_path = Path(storage_path)
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self._data: dict[str, Any] = self._load()

    def _load(self) -> dict[str, Any]:
        """Load memory from disk."""
        if self.storage_path.exists():
            with open(self.storage_path) as f:
                return json.load(f)
        return {}

    def _save(self) -> None:
        """Save memory to disk."""
        with open(self.storage_path, "w") as f:
            json.dump(self._data, f, indent=2)

    def get(self, key: str, default: Any = None) -> Any:
        """Get a value from memory."""
        return self._data.get(key, default)

    def set(self, key: str, value: Any) -> None:
        """Set a value in memory."""
        self._data[key] = value
        self._save()

    def delete(self, key: str) -> None:
        """Delete a key from memory."""
        if key in self._data:
            del self._data[key]
            self._save()

    def all(self) -> dict[str, Any]:
        """Get all memory data."""
        return self._data.copy()

    def clear(self) -> None:
        """Clear all memory."""
        self._data = {}
        self._save()
