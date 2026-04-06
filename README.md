# Learning Agent

A Python agent powered by Claude API, using ReAct (Reasoning + Acting) pattern for intelligent task execution.

## Features

- **ReAct Loop**: Reasons about tasks and takes actions iteratively
- **Tool Use**: Execute bash commands, read/write files via Claude API
- **Memory System**: Short-term session memory + long-term persistent memory
- **Interactive CLI**: Easy-to-use command-line interface

## Architecture

```
src/agent/
├── __init__.py    # Package exports
├── client.py      # Claude API client
├── core.py        # Agent ReAct loop
├── memory.py      # Short-term + long-term memory
├── prompts.py     # System prompts
├── tools.py       # Tool definitions (bash, read_file, write_file)
└── __main__.py    # Entry point
```

## Installation

```bash
pip install -e ".[dev]"
```

## Configuration

Create a `.env` file with your API credentials:

```bash
ANTHROPIC_AUTH_TOKEN=your_api_key_here
ANTHROPIC_BASE_URL=optional_custom_base_url  # optional
```

## Usage

```bash
# Run interactively
python -m agent

# Or from project root
python -m agent
```

Type `exit` or `quit` to end the session.

## Development

```bash
# Run tests
pytest

# Lint
ruff check .

# Format
ruff format .
```

## Tech Stack

- Python 3.10+
- Claude API (Anthropic SDK)
- ReAct reasoning pattern
- pytest + ruff
