"""Tool definitions for the agent."""

from typing import Any

from .bash import TOOL as bash_tool
from .file import TOOLS as file_tools
from .memory import TOOLS as memory_tools

TOOLS: list[dict[str, Any]] = [bash_tool, *file_tools, *memory_tools]

__all__ = ["TOOLS"]
