"""Claude API client for the agent."""

import os
from typing import Any

from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()


class ClaudeClient:
    """Client for interacting with Claude API."""

    def __init__(self, model: str = "MiniMax-M2.7"):
        self.client = Anthropic(
            api_key=os.environ.get("ANTHROPIC_AUTH_TOKEN"),
            base_url=os.environ.get("ANTHROPIC_BASE_URL"),
        )
        self.model = model

    def generate(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]],
        max_tokens: int = 4096,
        system: str | None = None,
    ) -> Any:
        """Generate a response from Claude.

        Args:
            messages: List of message dicts with 'role' and 'content'
            tools: List of tool definitions
            max_tokens: Maximum tokens to generate
            system: Optional system prompt

        Returns:
            Anthropic message response
        """
        return self.client.messages.create(
            model=self.model,
            messages=messages,
            tools=tools,
            max_tokens=max_tokens,
            system=system,
        )
