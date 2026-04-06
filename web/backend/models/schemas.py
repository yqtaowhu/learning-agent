"""Pydantic schemas for API requests and responses."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel


class MemoryEntrySchema(BaseModel):
    """Memory entry schema."""
    id: str
    type: str
    content: str
    keywords: list[str]
    created_at: float
    accessed_at: float
    access_count: int
    ttl: int | None
    importance: int
    metadata: dict[str, Any] = {}


class CreateMemoryRequest(BaseModel):
    """Request to create a memory entry."""
    content: str
    type: str = "user"
    keywords: list[str] | None = None
    ttl: int | None = None
    importance: int = 3


class SessionSchema(BaseModel):
    """Session schema."""
    id: str
    created_at: float
    updated_at: float


class CreateSessionRequest(BaseModel):
    """Request to create a session."""
    messages: list[dict[str, str]] | None = None


class ChatMessageRequest(BaseModel):
    """WebSocket chat message from client."""
    type: str
    content: str | None = None


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    version: str
