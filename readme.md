# 🤖 Autonomous AI Agent

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![MCP](https://img.shields.io/badge/MCP-Model%20Context%20Protocol-green.svg)](https://modelcontextprotocol.io/)
[![Architecture](https://img.shields.io/badge/Architecture-Plan--Act--Observe-orange.svg)](#how-it-works)

A lightweight, modular AI agent that decomposes complex user requests into actionable tasks, dynamically selects the right tool for each step, executes them via an **MCP (Model Context Protocol)** server, and synthesizes a clear final response using an LLM as its reasoning engine.

---

## 🧠 How It Works

```text
  User Prompt
       │
       ▼
┌──────────────┐
│ Task Planner │  ──► Splits request into discrete tasks
└──────┬───────┘
       │
       ▼
  ┌─────────┐      ┌──────────┐      ┌──────────┐
  │ Planner │ ───► │ Executor │ ───► │  State   │
  └────┬────┘      └──────────┘      └────┬─────┘
       ▲                                  │
       └────────── (Loop Until Done) ─────┘
                       │
                       ▼
                 ┌───────────┐
                 │  Answer   │ ──► Final synthesized reply
                 └───────────┘
```

1. **Task Planner (`task_planner.py`)** — Analyzes the user's prompt and splits it into small, sequential tasks.
2. **Planner (`planner.py`)** — Evaluates the current state, picks the next task, and selects the optimal tool (or `NONE` if the LLM can answer directly).
3. **Executor (`executor.py`)** — Invokes the chosen tool via the MCP client and captures the output.
4. **Loop (`loop.py`)** — Orchestrates the **Plan → Act → Observe** cycle until all tasks are complete, featuring built-in error handling and a safety step limit.
5. **Answer (`answer.py`)** — Aggregates all gathered results and crafts the final human-friendly response.

---

## 🛠️ Available Tools (`server.py`)

The MCP server exposes the following built-in utilities to the agent:

| Tool | Description | Example Output |
| :--- | :--- | :--- |
| `current_time` | Fetches the current system date and time | `2026-12-09 12:48:00` |
| `roll_dice` | Simulates rolling a standard six-sided die | `4` |
| `generate_password` | Creates a cryptographically secure password | `x9#mK2$pL8@vQ1!` |

---

## 🚀 Quick Start

### 1. Prerequisites
Ensure you have **Python 3.10 or newer** installed on your system.

### 2. Installation
Clone the repository and set up an isolated virtual environment:

```bash
# Create a virtual environment
python3 -m venv .venv

# Activate the virtual environment (macOS/Linux)
source .venv/bin/activate

# Activate on Windows (PowerShell)
# .venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

### 3. Configuration
Copy the example environment file and add your LLM provider credentials:

```bash
cp .env.example .env
```

Edit `.env` with your configuration:

```env
BASE_URL=your_llm_provider_url
API_KEY=your_api_key
MODEL=your_model_name
```

---

## 💻 Usage

Launch the interactive agent runner:

```bash
python runner.py
```

Once running, enter a multi-step natural language request:

```text
> Get the current time and generate a secure password
```

---

## 📂 Project Architecture

| File | Role | Description |
| :--- | :--- | :--- |
| `runner.py` | **Entry Point** | Initializes the application and handles user input |
| `loop.py` | **Orchestrator** | Runs the core plan–act–observe execution loop |
| `task_planner.py` | **Decomposer** | Breaks down complex requests into atomic tasks |
| `planner.py` | **Decision Maker** | Selects the next task and assigns the best tool |
| `executor.py` | **Action Runner** | Executes tool calls and returns observations |
| `state.py` | **Memory** | Tracks pending tasks, completed steps, and results |
| `answer.py` | **Synthesizer** | Formats the final response from execution state |
| `mcp_client.py` | **Client Bridge** | Connects the agent to the MCP tool server |
| `server.py` | **Tool Server** | Hosts and exposes available tools via MCP |
| `llm.py` | **LLM Wrapper** | Shared client interface for communicating with the LLM |