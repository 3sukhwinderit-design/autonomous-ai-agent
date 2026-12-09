# Autonomous AI Agent

A lightweight AI agent that breaks a user request into tasks, selects a tool for each task, executes it, and synthesizes a final answer. It uses an LLM as the reasoning engine and an **MCP (Model Context Protocol)** server to expose tools.

## How It Works

1. **Task Planner (`task_planner.py`)** — Splits the user's request into smaller, manageable tasks.
2. **Planner (`planner.py`)** — Selects the next task and picks the best tool (or `NONE` if the LLM can answer directly).
3. **Executor (`executor.py`)** — Runs the chosen tool and returns the result.
4. **Loop (`loop.py`)** — Repeats the plan–act–observe cycle until all tasks complete, with error handling and a step limit.
5. **Answer (`answer.py`)** — Generates the final response from the gathered results.

## Tools (`server.py`)

| Tool | Description |
| :--- | :--- |
| `current_time` | Returns the current date and time |
| `roll_dice` | Rolls a six-sided die |
| `generate_password` | Generates a secure password |

## Setup

1. **Install Python:** Ensure you have **Python 3.10+** installed.

2. **Create and activate a virtual environment:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
