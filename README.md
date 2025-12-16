# Agentic AI

Single autonomous agent with tool use and reasoning loop.

## Quick Start

```bash
pip install -r requirements.txt
export OPENAI_API_KEY=your-key
python main.py
```

## Features

- ReAct-style reasoning loop
- Built-in tools: calculator, shell, file I/O
- Safe command execution (allowlist)
- Configurable iteration limit

## Tools

| Tool | Description |
|------|-------------|
| `calculator` | Math expression evaluation |
| `shell_command` | Safe shell commands (ls, date, etc.) |
| `read_file` | Read file contents |
| `write_file` | Write to files |

## Usage

```python
from main import Agent

agent = Agent()
result = agent.run("Calculate 15% tip on $85.50")
```

## Extend

- Add web search tool
- Add database queries
- Implement memory/context persistence
