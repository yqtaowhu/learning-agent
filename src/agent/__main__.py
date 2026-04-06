"""Entry point for the agent."""

import sys
import os

# Add src to path for development
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

from agent.core import Agent


if __name__ == "__main__":
    agent = Agent()
    agent.run()
