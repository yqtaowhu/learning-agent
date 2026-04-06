"""Memory system for the agent."""

from __future__ import annotations

import json
import time
import uuid
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any


class MemoryType(Enum):
    """Types of long-term memory entries."""
    USER = "user"
    FEEDBACK = "feedback"
    PROJECT = "project"
    REFERENCE = "reference"
    SYSTEM = "system"


@dataclass
class MemoryEntry:
    """A single memory entry."""
    id: str
    type: MemoryType
    content: str
    keywords: list[str]
    created_at: float
    accessed_at: float
    access_count: int
    ttl: int | None
    importance: int
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "type": self.type.value,
            "content": self.content,
            "keywords": self.keywords,
            "created_at": self.created_at,
            "accessed_at": self.accessed_at,
            "access_count": self.access_count,
            "ttl": self.ttl,
            "importance": self.importance,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> MemoryEntry:
        return cls(
            id=data["id"],
            type=MemoryType(data["type"]),
            content=data["content"],
            keywords=data["keywords"],
            created_at=data["created_at"],
            accessed_at=data["accessed_at"],
            access_count=data["access_count"],
            ttl=data["ttl"],
            importance=data["importance"],
            metadata=data.get("metadata", {}),
        )


@dataclass
class MemoryConfig:
    """Configuration for the memory system."""
    long_term_storage_path: str = ".data/memory.json"
    session_storage_path: str = ".data/sessions.json"
    default_ttl: int = 604800  # 7 days
    max_ttl: int = 2592000  # 30 days
    max_entries: int = 10000
    max_short_messages: int = 100
    gc_threshold: float = 0.2
    context_max_tokens: int = 4000


class ShortTermMemory:
    """Stores conversation history within a session."""

    def __init__(self, max_messages: int = 100):
        self._messages: list[dict[str, str]] = []
        self._max_messages = max_messages

    def add_user_message(self, content: str) -> None:
        """Add a user message to history."""
        self._messages.append({"role": "user", "content": content})

    def add_assistant_message(self, content: str) -> None:
        """Add an assistant message to history."""
        self._messages.append({"role": "assistant", "content": content})

    def add_tool_result(self, tool_name: str, tool_input: dict, result: str) -> None:
        """Add a tool use and its result to history."""
        self._messages.append({
            "role": "user",
            "content": f"<tool_use>\n<tool name=\"{tool_name}\">\n<input>{json.dumps(tool_input)}</input>\n</tool>\n<output>{result}</output>\n</tool_use>"
        })

    def get_messages(self) -> list[dict[str, str]]:
        """Get all messages."""
        return self._messages

    def get_recent(self, n: int) -> list[dict[str, str]]:
        """Get the n most recent messages."""
        return self._messages[-n:] if n < len(self._messages) else self._messages

    def clear(self) -> None:
        """Clear all messages."""
        self._messages = []

    @property
    def message_count(self) -> int:
        return len(self._messages)

    def needs_summarize(self, threshold: int = 50) -> bool:
        """Check if messages should be summarized."""
        return len(self._messages) > threshold

    def set_messages(self, messages: list[dict[str, str]]) -> None:
        """Set messages directly (used for session restore)."""
        self._messages = messages


class SessionManager:
    """Manages session persistence for conversation history."""

    def __init__(self, storage_path: str | None = None):
        if storage_path is None:
            storage_path = MemoryConfig().session_storage_path
        self._storage_path = Path(storage_path)
        self._storage_path.parent.mkdir(parents=True, exist_ok=True)
        self._sessions: dict[str, dict[str, Any]] = self._load()

    def _load(self) -> dict[str, Any]:
        """Load sessions from disk."""
        if self._storage_path.exists():
            try:
                with open(self._storage_path, encoding="utf-8") as f:
                    data = json.load(f)
                    return data.get("sessions", {})
            except (json.JSONDecodeError, KeyError):
                return {}
        return {}

    def _save(self) -> None:
        """Save sessions to disk."""
        if self._storage_path.exists():
            try:
                with open(self._storage_path, encoding="utf-8") as f:
                    data = json.load(f)
            except (json.JSONDecodeError, KeyError):
                data = {}
        else:
            data = {"version": 2, "entries": {}, "sessions": {}, "index": {}}
        data["sessions"] = self._sessions
        with open(self._storage_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def save(self, short_memory: ShortTermMemory, session_id: str | None = None) -> str:
        """Save a session and return its ID."""
        if session_id is None:
            session_id = str(uuid.uuid4())
        self._sessions[session_id] = {
            "created_at": time.time(),
            "updated_at": time.time(),
            "messages": short_memory.get_messages(),
        }
        self._save()
        return session_id

    def load(self, session_id: str) -> ShortTermMemory | None:
        """Load a session by ID."""
        if session_id not in self._sessions:
            return None
        session = self._sessions[session_id]
        memory = ShortTermMemory()
        memory.set_messages(session["messages"])
        return memory

    def list_sessions(self) -> list[dict[str, Any]]:
        """List all saved sessions."""
        return [
            {"id": sid, "created_at": s["created_at"], "updated_at": s["updated_at"]}
            for sid, s in self._sessions.items()
        ]

    def delete_session(self, session_id: str) -> bool:
        """Delete a session."""
        if session_id in self._sessions:
            del self._sessions[session_id]
            self._save()
            return True
        return False


class LongTermMemory:
    """Persistent storage for important information with search and TTL."""

    def __init__(self, config: MemoryConfig | None = None):
        self._config = config or MemoryConfig()
        self._storage_path = Path(self._config.long_term_storage_path)
        self._storage_path.parent.mkdir(parents=True, exist_ok=True)
        self._entries: dict[str, MemoryEntry] = {}
        self._index_by_type: dict[MemoryType, list[str]] = {t: [] for t in MemoryType}
        self._index_by_keyword: dict[str, list[str]] = {}
        self._load()

    def _load(self) -> None:
        """Load memory from disk."""
        if self._storage_path.exists():
            try:
                with open(self._storage_path, encoding="utf-8") as f:
                    data = json.load(f)
                    entries_data = data.get("entries", {})
                    for eid, edata in entries_data.items():
                        entry = MemoryEntry.from_dict(edata)
                        self._entries[eid] = entry
                        self._reindex_entry(entry)
            except (json.JSONDecodeError, KeyError):
                self._entries = {}
                self._rebuild_index()
        else:
            self._entries = {}
            self._rebuild_index()

    def _save(self) -> None:
        """Save memory to disk."""
        if self._storage_path.exists():
            try:
                with open(self._storage_path, encoding="utf-8") as f:
                    data = json.load(f)
            except (json.JSONDecodeError, KeyError):
                data = {"version": 2, "entries": {}, "sessions": {}, "index": {}}
        else:
            data = {"version": 2, "entries": {}, "sessions": {}, "index": {}}
        data["entries"] = {eid: entry.to_dict() for eid, entry in self._entries.items()}
        with open(self._storage_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def _reindex_entry(self, entry: MemoryEntry) -> None:
        """Index a single entry."""
        if entry.type not in self._index_by_type:
            self._index_by_type[entry.type] = []
        if entry.id not in self._index_by_type[entry.type]:
            self._index_by_type[entry.type].append(entry.id)
        for keyword in entry.keywords:
            if keyword not in self._index_by_keyword:
                self._index_by_keyword[keyword] = []
            if entry.id not in self._index_by_keyword[keyword]:
                self._index_by_keyword[keyword].append(entry.id)

    def _rebuild_index(self) -> None:
        """Rebuild the entire index."""
        self._index_by_type = {t: [] for t in MemoryType}
        self._index_by_keyword = {}
        for entry in self._entries.values():
            self._reindex_entry(entry)

    def add(
        self,
        entry_type: MemoryType,
        content: str,
        keywords: list[str] | None = None,
        ttl: int | None = None,
        importance: int = 3,
        metadata: dict[str, Any] | None = None,
    ) -> str:
        """Add a new memory entry and return its ID."""
        entry_id = str(uuid.uuid4())
        now = time.time()
        entry = MemoryEntry(
            id=entry_id,
            type=entry_type,
            content=content,
            keywords=keywords or [],
            created_at=now,
            accessed_at=now,
            access_count=0,
            ttl=ttl,
            importance=importance,
            metadata=metadata or {},
        )
        self._entries[entry_id] = entry
        self._reindex_entry(entry)
        self._save()
        return entry_id

    def get(self, entry_id: str) -> MemoryEntry | None:
        """Get a memory entry by ID."""
        if entry_id in self._entries:
            entry = self._entries[entry_id]
            entry.accessed_at = time.time()
            entry.access_count += 1
            self._save()
            return entry
        return None

    def get_by_type(self, entry_type: MemoryType) -> list[MemoryEntry]:
        """Get all entries of a specific type."""
        return [self._entries[eid] for eid in self._index_by_type.get(entry_type, []) if eid in self._entries]

    def search(self, query: str, types: list[MemoryType] | None = None) -> list[MemoryEntry]:
        """Search memories by query string and content."""
        # Split query into terms, handling both space-separated and continuous Chinese text
        query_lower = query.lower()
        query_terms = [t.strip() for t in query_lower.split() if t.strip()]
        results: list[tuple[float, MemoryEntry]] = []

        candidate_ids: set[str]
        if types:
            candidate_ids = set()
            for t in types:
                candidate_ids.update(self._index_by_type.get(t, []))
        else:
            candidate_ids = set(self._entries.keys())

        for eid in candidate_ids:
            if eid not in self._entries:
                continue
            entry = self._entries[eid]

            # Check TTL expiration
            if entry.ttl is not None:
                if time.time() - entry.created_at > entry.ttl:
                    continue

            score = 0.0
            entry_keywords_lower = [kw.lower() for kw in entry.keywords]
            entry_content_lower = entry.content.lower()

            # Score by keyword match
            for term in query_terms:
                if term in entry_keywords_lower:
                    score += 2.0
                # Score by content substring match (important for Chinese)
                if term in entry_content_lower:
                    score += 1.5
                # Score by keyword substring match (fuzzy)
                for kw in entry_keywords_lower:
                    if term in kw or kw in term:
                        score += 0.5

            if score > 0:
                results.append((score, entry))

        results.sort(key=lambda x: -x[0])
        return [entry for _, entry in results]

    def update(self, entry_id: str, **kwargs) -> bool:
        """Update a memory entry."""
        if entry_id not in self._entries:
            return False
        entry = self._entries[entry_id]
        for key, value in kwargs.items():
            if hasattr(entry, key):
                setattr(entry, key, value)
        self._save()
        return True

    def delete(self, entry_id: str) -> bool:
        """Delete a memory entry."""
        if entry_id in self._entries:
            del self._entries[entry_id]
            self._rebuild_index()
            self._save()
            return True
        return False

    def cleanup(self) -> int:
        """Remove expired entries and return count."""
        now = time.time()
        expired = []
        for eid, entry in self._entries.items():
            if entry.ttl is not None and now - entry.created_at > entry.ttl:
                expired.append(eid)
        for eid in expired:
            del self._entries[eid]
        if expired:
            self._rebuild_index()
            self._save()
        return len(expired)

    def gc(self) -> int:
        """Garbage collect low-value entries."""
        if not self._entries:
            return 0
        scored = []
        for entry in self._entries.values():
            hours_old = (time.time() - entry.accessed_at) / 3600
            score = entry.importance + min(entry.access_count, 10) * 0.1 + max(0, 5 - hours_old / 24)
            scored.append((score, entry.id))
        scored.sort(key=lambda x: x[0])
        threshold = int(len(scored) * self._config.gc_threshold)
        removed = []
        for _, eid in scored[:threshold]:
            del self._entries[eid]
            removed.append(eid)
        if removed:
            self._rebuild_index()
            self._save()
        return len(removed)

    def all(self) -> list[MemoryEntry]:
        """Get all memory entries."""
        return list(self._entries.values())


class ContextBuilder:
    """Builds context by injecting relevant memories into prompts."""

    def __init__(self, short_term: ShortTermMemory, long_term: LongTermMemory):
        self._short = short_term
        self._long = long_term

    def inject(
        self,
        messages: list[dict[str, str]],
        system_prompt: str,
        max_tokens: int = 4000,
    ) -> tuple[list[dict[str, str]], str]:
        """Inject relevant long-term memories into context."""
        # Get recent messages to determine relevance
        recent = self._short.get_recent(5)
        recent_text = " ".join(m.get("content", "") for m in recent)

        # Also extract key terms from system prompt for better recall
        combined_query = f"{recent_text} {system_prompt}"

        # Search relevant memories with expanded query
        relevant = self._long.search(combined_query)
        relevant = relevant[:10]  # Limit to top 10

        if not relevant:
            return messages, system_prompt

        # Build context section
        context_parts = ["## Long-term Memory Context"]
        for entry in relevant:
            context_parts.append(f"**[{entry.type.value}]** {entry.content}")
        memory_context = "\n".join(context_parts)

        # Prepend to system prompt
        enhanced_system = f"{system_prompt}\n\n{memory_context}"
        return messages, enhanced_system


class MemoryManager:
    """Unified interface for all memory operations."""

    def __init__(self, config: MemoryConfig | None = None):
        self._config = config or MemoryConfig()
        self.short = ShortTermMemory(max_messages=self._config.max_short_messages)
        self.sessions = SessionManager(storage_path=self._config.session_storage_path)
        self.long = LongTermMemory(config=self._config)
        self.context = ContextBuilder(self.short, self.long)

    def add_user_message(self, content: str) -> None:
        self.short.add_user_message(content)

    def add_assistant_message(self, content: str) -> None:
        self.short.add_assistant_message(content)

    def add_tool_result(self, tool_name: str, tool_input: dict, result: str) -> None:
        self.short.add_tool_result(tool_name, tool_input, result)

    def get_messages(self) -> list[dict[str, str]]:
        return self.short.get_messages()

    def get_context_for_api(
        self,
        system_prompt: str,
        max_tokens: int | None = None,
    ) -> tuple[list[dict[str, str]], str]:
        """Get enhanced context for API call."""
        return self.context.inject(
            messages=self.short.get_messages(),
            system_prompt=system_prompt,
            max_tokens=max_tokens or self._config.context_max_tokens,
        )

    def remember(
        self,
        content: str,
        type: MemoryType = MemoryType.USER,
        keywords: list[str] | None = None,
        ttl: int | None = None,
        importance: int = 3,
    ) -> str:
        """Store something in long-term memory."""
        return self.long.add(type, content, keywords, ttl, importance)

    def recall(self, query: str = "", type: MemoryType | None = None) -> list[MemoryEntry]:
        """Search long-term memory."""
        types = [type] if type else None
        return self.long.search(query, types)

    def forget(self, entry_id: str) -> bool:
        """Delete a memory entry."""
        return self.long.delete(entry_id)

    def cleanup_expired(self) -> int:
        """Remove expired memory entries."""
        return self.long.cleanup()

    def gc(self) -> int:
        """Garbage collect low-value entries."""
        return self.long.gc()

    def save_session(self, session_id: str | None = None) -> str:
        """Save current session."""
        return self.sessions.save(self.short, session_id)

    def load_session(self, session_id: str) -> bool:
        """Load a session."""
        memory = self.sessions.load(session_id)
        if memory:
            self.short = memory
            self.context = ContextBuilder(self.short, self.long)
            return True
        return False

    def list_sessions(self) -> list[dict[str, Any]]:
        """List all saved sessions."""
        return self.sessions.list_sessions()
