"""Core agent implementation with ReAct loop."""

import json
import os
import subprocess
import sys
from typing import Any

from .client import ClaudeClient
from .memory import LongTermMemory, ShortTermMemory
from .prompts import SYSTEM_PROMPT
from .tools import TOOLS


class Agent:
    """A simple ReAct agent with memory capabilities."""

    def __init__(self, model: str = "claude-opus-4-5-20251120"):
        self.client = ClaudeClient(model=model)
        self.short_memory = ShortTermMemory()
        self.long_memory = LongTermMemory()
        self.tools = TOOLS

    def run(self) -> None:
        """Run the agent interactively."""
        print("Learning Agent initialized. Type 'exit' or 'quit' to end the session.")
        print("-" * 50)

        while True:
            try:
                user_input = input("\n> ")
            except (EOFError, KeyboardInterrupt):
                print("\nGoodbye!")
                break

            if user_input.lower() in ("exit", "quit"):
                print("Goodbye!")
                break

            if not user_input.strip():
                continue

            self.short_memory.add_user_message(user_input)
            self._react_loop()

    def _react_loop(self) -> None:
        """Run the ReAct reasoning loop."""
        max_iterations = 20
        iteration = 0

        while iteration < max_iterations:
            iteration += 1
            response = self.client.generate(
                messages=self.short_memory.get_messages(),
                tools=self.tools,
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
                self.short_memory.add_assistant_message(
                    f"I need to use the {tool_name} tool."
                )
                self.short_memory.add_tool_result(tool_name, tool_input, result)

            elif text_block:
                text = text_block.text
                self.short_memory.add_assistant_message(text)
                print(f"\n{text}")
                break

    def _execute_tool(self, tool_name: str, tool_input: dict[str, Any]) -> str:
        """Execute a tool and return its result."""
        if tool_name == "bash":
            return self._tool_bash(tool_input["command"])
        elif tool_name == "read_file":
            return self._tool_read_file(tool_input["path"])
        elif tool_name == "write_file":
            return self._tool_write_file(tool_input["path"], tool_input["content"])
        else:
            return f"Unknown tool: {tool_name}"

    def _tool_bash(self, command: str) -> str:
        """Execute a bash command."""
        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=30,
            )
            output = result.stdout
            if result.stderr:
                output += "\n[stderr]\n" + result.stderr
            return output or "[no output]"
        except subprocess.TimeoutExpired:
            return "[command timed out]"
        except Exception as e:
            return f"[error: {e}]"

    def _tool_read_file(self, path: str) -> str:
        """Read a file."""
        try:
            with open(path) as f:
                return f.read()
        except FileNotFoundError:
            return f"[file not found: {path}]"
        except Exception as e:
            return f"[error: {e}]"

    def _tool_write_file(self, path: str, content: str) -> str:
        """Write content to a file."""
        try:
            with open(path, "w") as f:
                f.write(content)
            return f"[written to {path}]"
        except Exception as e:
            return f"[error: {e}]"
