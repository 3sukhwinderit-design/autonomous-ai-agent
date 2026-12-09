import json

from llm import client, MODEL


def build_tool_descriptions(tools):

    descriptions = ""

    for tool in tools:

        # CHANGE: input_schema (new name, no warning)
        inputs = json.dumps(
            tool.input_schema.get("properties", {})
        )

        descriptions += f"""
Tool: {tool.name}
Description: {tool.description}
Inputs: {inputs}
----------------------------
"""

    return descriptions


def build_task_list(state):

    lines = []

    for number, item in enumerate(state["tasks"], start=1):
        lines.append(
            f"{number}. [{item['status']}] {item['task']}"
        )

    return "\n".join(lines)


def short_observations(state, limit=300):

    # CHANGE: long results are cut short, so the planner
    # prompt stays small and the LLM answers faster.
    lines = []

    for item in state["observations"]:

        text = str(item["observation"])

        if len(text) > limit:
            text = text[:limit] + "..."

        lines.append(f"- {item['action']}: {text}")

    return "\n".join(lines)


def planner(state, tools):

    tool_descriptions = build_tool_descriptions(tools)
    task_list = build_task_list(state)
    observations = short_observations(state)

    prompt = f"""
You are an AI planner.

Your job is to pick the next pending task
and the best way to complete it.

User Request:
{state["user_request"]}

Tasks (number, status, text):
{task_list}

Observations so far:
{observations}

Available Tools:
{tool_descriptions}

Rules:

1. Pick only ONE task, and it must be pending.

2. Refer to the task by its NUMBER (TASK_ID).

3. Do the pending tasks in order, starting
   with the lowest number.

4. Only use a tool if it directly does what the
   task says. If no tool matches (for example
   planning or explaining), use TOOL: NONE.

5. If the tool needs inputs, give them as JSON
   in ARGS. If it needs none, use {{}}.

6. If an action failed, try a different tool
   or different ARGS.

7. If there are no pending tasks, return ONLY:

FINISH

8. Otherwise return exactly three lines:

TASK_ID: <number>
TOOL: <tool_name or NONE>
ARGS: <json object>

9. Do not explain anything.

Next Decision:
"""

    response = client.chat.completions.create(
        model=MODEL,
        temperature=0,
        messages=[
            {
                "role": "system",
                "content": "You are an AI planner."
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content.strip()
