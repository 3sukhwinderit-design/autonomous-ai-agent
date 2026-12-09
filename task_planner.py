import re

from llm import client, MODEL


MAX_TASKS = 4   # hard limit on how many tasks


def decompose_task(user_request, tools):

    # CHANGE: the task planner now knows which tools exist,
    # so it can plan tasks that match them.
    tool_list = "\n".join(
        f"- {tool.name}: {tool.description}"
        for tool in tools
    )

    prompt = f"""
You are an AI task planner.

Break the user's request into smaller tasks.

Available tools:
{tool_list}

Rules:

1. Create at most {MAX_TASKS} tasks.
2. Put tasks in execution order.
3. If the user asks for something a tool can do
   (time, dice, password), make it its own task.
   Tasks that no tool can do (planning, explaining,
   writing) are still valid tasks. The agent will
   answer those itself. Never say that tools cannot
   help, and never return a sentence about tools.
   Always return at least one task.
4. Do not create two tasks that do the same thing.
5. Only create tasks the user actually asked for.
   Do not add extra steps like booking, packing
   or confirming.
6. Each task should be a short action.
7. Return one task per line.
8. Do not number the tasks.
9. Do not explain anything.

User Request:

{user_request}
"""

    response = client.chat.completions.create(
        model=MODEL,
        temperature=0,
        messages=[
            {
                "role": "system",
                "content": "You are an AI task planner."
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    result = response.choices[0].message.content.strip()

    tasks = []

    for line in result.splitlines():

        # remove "1." or "-" if the LLM adds them anyway
        line = re.sub(
            r"^\s*(\d+[.)]|[-*•])\s*", "", line
        ).strip()

        if line:
            tasks.append(line)

    # Fallback: if the LLM gave nothing useful,
    # use the user's own request as the single task.
    if not tasks:
        tasks = [user_request]

    return tasks[:MAX_TASKS]
