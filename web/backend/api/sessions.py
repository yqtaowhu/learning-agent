"""Session API endpoints."""

from fastapi import APIRouter, HTTPException
from typing import Any

from ..agent_server import WebAgent
from ..models.schemas import CreateSessionRequest, SessionSchema

router = APIRouter()


def get_agent() -> WebAgent:
    """Get agent instance."""
    return WebAgent()


@router.get("/api/sessions", response_model=list[SessionSchema])
async def list_sessions() -> list[dict[str, Any]]:
    """List all sessions."""
    agent = get_agent()
    return agent.list_sessions()


@router.post("/api/sessions", response_model=dict[str, Any])
async def create_session(request: CreateSessionRequest | None = None) -> dict[str, Any]:
    """Create or save a session."""
    agent = get_agent()
    if request and request.messages:
        agent.memory.short.set_messages(request.messages)
    session_id = agent.save_session()
    return {"id": session_id}


@router.get("/api/sessions/{session_id}", response_model=dict[str, Any])
async def get_session(session_id: str) -> dict[str, Any]:
    """Load a session."""
    agent = get_agent()
    if not agent.load_session(session_id):
        raise HTTPException(status_code=404, detail="Session not found")
    messages = agent.memory.get_messages()
    return {"id": session_id, "messages": messages}


@router.delete("/api/sessions/{session_id}", response_model=dict[str, bool])
async def delete_session(session_id: str) -> dict[str, bool]:
    """Delete a session."""
    agent = get_agent()
    success = agent.delete_session(session_id)
    if not success:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"success": True}
