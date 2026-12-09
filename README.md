🤖 Autonomous AI AgentA lightweight, modular AI agent that decomposes complex user requests into actionable tasks, dynamically selects the right tool for each step, executes them via an MCP (Model Context Protocol) server, and synthesizes a clear final response using an LLM as its reasoning engine.🧠 How It Works  User Prompt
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
Task Planner (task_planner.py) — Analyzes the user's prompt and splits it into small, sequential tasks.Planner (planner.py) — Evaluates the current state, picks the next task, and selects the optimal tool (or NONE if the LLM can answer directly).Executor (executor.py) — Invokes the chosen tool via the MCP client and captures the output.Loop (loop.py) — Orchestrates the Plan → Act → Observe cycle until all tasks are complete, featuring built-in error handling and a safety step limit.Answer (answer.py) — Aggregates all gathered results and crafts the final human-friendly response.🛠️ Available Tools (server.py)The MCP server exposes the following built-in utilities to the agent:ToolDescriptionExample Outputcurrent_timeFetches the current system date and time2026-12-09 12:48:00roll_diceSimulates rolling a standard six-sided die4generate_passwordCreates a cryptographically secure passwordx9#mK2$pL8@vQ1!🚀 Quick Start1. PrerequisitesEnsure you have Python 3.10 or newer installed on your system.2. InstallationClone the repository and set up an isolated virtual environment:# Create a virtual environment
python3 -m venv .venv

# Activate the virtual environment (macOS/Linux)
source .venv/bin/activate

# Activate on Windows (PowerShell)
# .venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
3. ConfigurationCopy the example environment file and add your LLM provider credentials:cp .env.example .env
Edit .env with your configuration:BASE_URL=your_llm_provider_url
API_KEY=your_api_key
MODEL=your_model_name
💻 UsageLaunch the interactive agent runner:python runner.py
Once running, enter a multi-step natural language request:> Get the current time and generate a secure password
📂 Project ArchitectureFileRoleDescriptionrunner.pyEntry PointInitializes the application and handles user inputloop.pyOrchestratorRuns the core plan–act–observe execution looptask_planner.pyDecomposerBreaks down complex requests into atomic tasksplanner.pyDecision MakerSelects the next task and assigns the best toolexecutor.pyAction RunnerExecutes tool calls and returns observationsstate.pyMemoryTracks pending tasks, completed steps, and resultsanswer.pySynthesizerFormats the final response from execution statemcp_client.pyClient BridgeConnects the agent to the MCP tool serverserver.pyTool ServerHosts and exposes available tools via MCPllm.pyLLM WrapperShared client interface for communicating with the LLM
