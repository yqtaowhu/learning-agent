"""WebSocket chat endpoint."""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from ..agent_server import WebAgent
from ..models.events import ServerEvent

router = APIRouter()


@router.websocket("/ws/chat")
async def chat_endpoint(websocket: WebSocket):
    """Handle chat WebSocket connection."""
    await websocket.accept()
    agent = WebAgent()

    try:
        while True:
            data = await websocket.receive_json()

            if data.get("type") == "user_message":
                content = data.get("content", "")
                if not content:
                    await websocket.send_json(ServerEvent.error("Empty message"))
                    continue

                try:
                    async for event in agent.run_stream(content):
                        await websocket.send_json(event)
                        if event.get("type") == "done":
                            break
                except Exception as e:
                    await websocket.send_json(ServerEvent.error(str(e)))

            elif data.get("type") == "clear":
                agent.clear_conversation()

            elif data.get("type") == "save_session":
                session_id = agent.save_session()
                await websocket.send_json({"type": "session_saved", "id": session_id})

    except WebSocketDisconnect:
        pass
