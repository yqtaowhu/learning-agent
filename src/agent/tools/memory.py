"""Memory operation tools implementation."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..memory import MemoryManager

TOOLS = [
    {
        "name": "remember",
        "description": "Store important information in long-term memory for future reference.",
        "input_schema": {
            "type": "object",
            "properties": {
                "content": {
                    "type": "string",
                    "description": "The information to remember",
                },
                "type": {
                    "type": "string",
                    "enum": ["user", "feedback", "project", "reference"],
                    "description": "Type of memory",
                },
                "keywords": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Keywords for searching this memory",
                },
                "importance": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 5,
                    "description": "Importance level (1-5)",
                },
                "ttl": {
                    "type": "integer",
                    "description": "Seconds until this memory expires",
                },
            },
            "required": ["content"],
        },
    },
    {
        "name": "recall",
        "description": "Search long-term memory for relevant information.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Search query",
                },
                "type": {
                    "type": "string",
                    "enum": ["user", "feedback", "project", "reference"],
                    "description": "Filter by memory type",
                },
            },
        },
    },
    {
        "name": "forget",
        "description": "Delete a memory entry by ID.",
        "input_schema": {
            "type": "object",
            "properties": {
                "id": {
                    "type": "string",
                    "description": "Memory entry ID to remove",
                },
            },
            "required": ["id"],
        },
    },
]


def execute_remember(memory: "MemoryManager", **kwargs) -> str:
    """Store information in long-term memory."""
    from ..memory import MemoryType

    content = kwargs.get("content", "")
    type_str = kwargs.get("type", "user")
    keywords = kwargs.get("keywords", [])
    importance = kwargs.get("importance", 3)
    ttl = kwargs.get("ttl")

    try:
        mem_type = MemoryType(type_str)
    except ValueError:
        mem_type = MemoryType.USER

    entry_id = memory.remember(
        content=content,
        type=mem_type,
        keywords=keywords,
        importance=importance,
        ttl=ttl,
    )
    return f"[remembered: {entry_id}]"


def execute_recall(memory: "MemoryManager", **kwargs) -> str:
    """Search long-term memory."""
    from ..memory import MemoryType

    query = kwargs.get("query", "")
    type_str = kwargs.get("type")

    mem_type = None
    if type_str:
        try:
            mem_type = MemoryType(type_str)
        except ValueError:
            pass

    results = memory.recall(query=query, type=mem_type)

    if not results:
        return "[no matching memories found]"

    lines = ["## Search Results"]
    for entry in results:
        lines.append(f"- **[{entry.type.value}]** {entry.content}")
        if entry.keywords:
            lines.append(f"  Keywords: {', '.join(entry.keywords)}")
    return "\n".join(lines)


def execute_forget(memory: "MemoryManager", **kwargs) -> str:
    """Delete a memory entry."""
    entry_id = kwargs.get("id", "")
    if memory.forget(entry_id):
        return f"[forgotten: {entry_id}]"
    return f"[entry not found: {entry_id}]"
