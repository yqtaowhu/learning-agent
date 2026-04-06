"""Core agent implementation with ReAct loop."""

from typing import Any

from .client import ClaudeClient
from .memory import MemoryConfig, MemoryManager
from .prompts import SYSTEM_PROMPT
from .tools import TOOLS


class Agent:
    """A ReAct agent with comprehensive memory capabilities."""

    def __init__(self, model: str = "claude-opus-4-5-20251120", memory_config: MemoryConfig | None = None):
        self.client = ClaudeClient(model=model)
        self.memory = MemoryManager(config=memory_config)
        self.tools = TOOLS

    def run(self, session_id: str | None = None) -> None:
        """Run the agent interactively."""
        print("Learning Agent initialized. Type 'exit' or 'quit' to end the session.")
        print("-" * 50)

        # Resume session if requested
        if session_id:
            if self.memory.load_session(session_id):
                print(f"Resumed session: {session_id}")
            else:
                print(f"Session not found: {session_id}")

        while True:
            try:
                user_input = input("\n> ")
            except (EOFError, KeyboardInterrupt):
                self._save_session()
                print("\nGoodbye!")
                break

            if user_input.lower() in ("exit", "quit"):
                self._save_session()
                print("Goodbye!")
                break

            if not user_input.strip():
                continue

            self.memory.add_user_message(user_input)
            self._react_loop()

    def _save_session(self) -> None:
        """Save current session."""
        self.memory.save_session()

    def _react_loop(self) -> None:
        """Run the ReAct reasoning loop."""
        max_iterations = 20
        iteration = 0

        while iteration < max_iterations:
            iteration += 1

            # Get messages with injected long-term context
            messages, system_prompt = self.memory.get_context_for_api(
                system_prompt=SYSTEM_PROMPT,
                max_tokens=4000
            )

            response = self.client.generate(
                messages=messages,
                tools=self.tools,
                system=system_prompt,
            )

            if not response.content:
                continue

            # Find the first text or tool_use block (skip thinking blocks)
            text_block = None
            tool_block = None
            for block in response.content:
                if block.type == "text":
                    text_block = block
                    break
                elif block.type == "tool_use":
                    tool_block = block
                    break

            # Handle tool uses
            if tool_block:
                tool_name = tool_block.name
                tool_input = tool_block.input

                # Execute tool
                result = self._execute_tool(tool_name, tool_input)

                # Add assistant message (the tool use) and tool result
                self.memory.add_assistant_message(
                    f"I need to use the {tool_name} tool."
                )
                self.memory.add_tool_result(tool_name, tool_input, result)

            elif text_block:
                text = text_block.text
                self.memory.add_assistant_message(text)
                print(f"\n{text}")
                break

    def _execute_tool(self, tool_name: str, tool_input: dict[str, Any]) -> str:
        """Execute a tool and return its result."""
        if tool_name == "bash":
            from .tools.bash import execute
            return execute(tool_input["command"])
        elif tool_name == "read_file":
            from .tools.file import execute_read
            return execute_read(tool_input["path"])
        elif tool_name == "write_file":
            from .tools.file import execute_write
            return execute_write(tool_input["path"], tool_input["content"])
        elif tool_name == "remember":
            from .tools.memory import execute_remember
            return execute_remember(self.memory, **tool_input)
        elif tool_name == "recall":
            from .tools.memory import execute_recall
            return execute_recall(self.memory, **tool_input)
        elif tool_name == "forget":
            from .tools.memory import execute_forget
            return execute_forget(self.memory, **tool_input)
        else:
            return f"Unknown tool: {tool_name}"
