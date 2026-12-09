Autonomous AI Agent

A small AI agent that breaks a request into tasks, picks a tool for each task, runs it, and gives a final answer.

It uses an LLM as the "brain" and an MCP server for tools.

How it works
Task planner (task_planner.py) splits the request into small tasks.
Planner (planner.py) picks the next task and the best tool (or NONE if the LLM can answer it directly).
Executor (executor.py) runs the tool and returns the result.
Loop (loop.py) repeats until all tasks are done, with error handling and a step limit.
Answer (answer.py) writes the final reply.
Tools (in server.py)
current_time - returns the current date and time
roll_dice - rolls a six-sided dice
generate_password - generates a secure password
Setup
Install Python 3.10 or newer.
Create and activate a virtual environment:
python3 -m venv .venv
source .venv/bin/activate
Install the requirements:
pip install -r requirements.txt
Copy .env.example to .env and fill in your values:
BASE_URL=your LLM provider URL
API_KEY=your key
MODEL=model name
Run
python runner.py

Then type a request, for example:

Get the current time and generate a secure password

Project files
File	Job
runner.py	Starts the program
loop.py	The main plan-act-observe loop
task_planner.py	Splits the request into tasks
planner.py	Chooses the next task and tool
executor.py	Runs the chosen tool
state.py	Keeps track of tasks and results
answer.py	Writes the final answer
mcp_client.py	Connects to the tool server
server.py	The tool server
llm.py	Shared LLM client
