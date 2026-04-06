"""Web-compatible Agent implementation with streaming support."""

import asyncio
import uuid
from typing import Any, AsyncGenerator

from agent.client import ClaudeClient
from agent.memory import MemoryConfig, MemoryManager, MemoryType
from agent.prompts import SYSTEM_PROMPT
from agent.tools import TOOLS
from .models.events import ServerEvent


class WebAgent:
    """Agent adapted for web use with streaming responses."""

    def __init__(self, model: str = "claude-opus-4-5-20251120"):
        self.client = ClaudeClient(model=model)
        self.memory = MemoryManager()
        self.tools = TOOLS
        self._current_session_id: str | None = None

    async def run_stream(self, user_input: str) -> AsyncGenerator[dict[str, Any], None]:
        """Run the agent with streaming event output."""
        self.memory.add_user_message(user_input)

        max_iterations = 20
        iteration = 0

        while iteration < max_iterations:
            iteration += 1

            messages, system_prompt = self.memory.get_context_for_api(
                system_prompt=SYSTEM_PROMPT,
                max_tokens=4000
            )

            # Run synchronous generate in executor to avoid blocking
            response = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: self.client.generate(
                    messages=messages,
                    tools=self.tools,
                    system=system_prompt,
                )
            )

            if not response.content:
                continue

            text_block = None
            tool_block = None
            thinking_text = ""

            for block in response.content:
                if block.type == "thinking":
                    # Thinking block has 'thinking' attribute, not 'text'
                    thinking_content = getattr(block, 'thinking', '') or getattr(block, 'text', '')
                    thinking_text += thinking_content
                    yield ServerEvent.thinking(thinking_content)
                elif block.type == "text":
                    text_block = block
                elif block.type == "tool_use":
                    tool_block = block

            if tool_block:
                tool_name = tool_block.name
                tool_input = tool_block.input
                tool_id = str(uuid.uuid4())

                yield ServerEvent.tool_call(tool_name, tool_input, tool_id)

                # Run tool execution in executor
                result = await asyncio.get_event_loop().run_in_executor(
                    None,
                    lambda: self._execute_tool(tool_name, tool_input)
                )

                yield ServerEvent.tool_result(tool_name, result, tool_id)

                self.memory.add_assistant_message(
                    f"I need to use the {tool_name} tool."
                )
                self.memory.add_tool_result(tool_name, tool_input, result)

            elif text_block:
                text = text_block.text
                self.memory.add_assistant_message(text)
                yield ServerEvent.assistant(text)
                yield ServerEvent.done()
                return

        yield ServerEvent.error("Max iterations reached")
        yield ServerEvent.done()

    def _execute_tool(self, tool_name: str, tool_input: dict) -> str:
        """Execute a tool and return its result."""
        if tool_name == "bash":
            from agent.tools.bash import execute
            return execute(tool_input["command"])
        elif tool_name == "read_file":
            from agent.tools.file import execute_read
            return execute_read(tool_input["path"])
        elif tool_name == "write_file":
            from agent.tools.file import execute_write
            return execute_write(tool_input["path"], tool_input["content"])
        elif tool_name == "remember":
            from agent.tools.memory import execute_remember
            return execute_remember(self.memory, **tool_input)
        elif tool_name == "recall":
            from agent.tools.memory import execute_recall
            return execute_recall(self.memory, **tool_input)
        elif tool_name == "forget":
            from agent.tools.memory import execute_forget
            return execute_forget(self.memory, **tool_input)
        else:
            return f"Unknown tool: {tool_name}"

    def save_session(self) -> str:
        """Save current session and return session ID."""
        session_id = self.memory.save_session()
        self._current_session_id = session_id
        return session_id

    def load_session(self, session_id: str) -> bool:
        """Load a session by ID."""
        if self.memory.load_session(session_id):
            self._current_session_id = session_id
            return True
        return False

    def list_sessions(self) -> list[dict[str, Any]]:
        """List all sessions."""
        return self.memory.list_sessions()

    def delete_session(self, session_id: str) -> bool:
        """Delete a session."""
        return self.memory.sessions.delete_session(session_id)

    def get_memory_entries(self) -> list[dict[str, Any]]:
        """Get all memory entries."""
        return [e.to_dict() for e in self.memory.long.all()]

    def search_memory(self, query: str, mem_type: str | None = None) -> list[dict[str, Any]]:
        """Search memory entries."""
        types = [MemoryType(mem_type)] if mem_type else None
        results = self.memory.long.search(query, types)
        return [e.to_dict() for e in results]

    def create_memory(
        self,
        content: str,
        mem_type: str = "user",
        keywords: list[str] | None = None,
        ttl: int | None = None,
        importance: int = 3,
    ) -> str:
        """Create a memory entry."""
        return self.memory.remember(
            content=content,
            type=MemoryType(mem_type),
            keywords=keywords,
            ttl=ttl,
            importance=importance,
        )

    def delete_memory(self, entry_id: str) -> bool:
        """Delete a memory entry."""
        return self.memory.forget(entry_id)

    def clear_conversation(self) -> None:
        """Clear short-term memory."""
        self.memory.short.clear()
        self._current_session_id = None
