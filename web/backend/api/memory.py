"""Memory API endpoints."""

from fastapi import APIRouter, HTTPException
from typing import Any

from ..agent_server import WebAgent
from ..models.schemas import CreateMemoryRequest, MemoryEntrySchema

router = APIRouter()


def get_agent() -> WebAgent:
    """Get agent instance."""
    return WebAgent()


@router.get("/api/memory", response_model=list[MemoryEntrySchema])
async def list_memory() -> list[dict[str, Any]]:
    """List all memory entries."""
    agent = get_agent()
    return agent.get_memory_entries()


@router.get("/api/memory/search")
async def search_memory(q: str = "", type: str | None = None) -> list[MemoryEntrySchema]:
    """Search memory entries."""
    agent = get_agent()
    return agent.search_memory(q, type)


@router.post("/api/memory", response_model=dict[str, str])
async def create_memory(request: CreateMemoryRequest) -> dict[str, str]:
    """Create a memory entry."""
    agent = get_agent()
    entry_id = agent.create_memory(
        content=request.content,
        mem_type=request.type,
        keywords=request.keywords,
        ttl=request.ttl,
        importance=request.importance,
    )
    return {"id": entry_id}


@router.delete("/api/memory/{entry_id}", response_model=dict[str, bool])
async def delete_memory(entry_id: str) -> dict[str, bool]:
    """Delete a memory entry."""
    agent = get_agent()
    success = agent.delete_memory(entry_id)
    if not success:
        raise HTTPException(status_code=404, detail="Memory entry not found")
    return {"success": True}
