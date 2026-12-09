from mcp_client import execute_tool
from llm import client as llm_client, MODEL


def answer_directly(task, state):

    # Tool results gathered so far (time, passwords, ...).
    # CHANGE: the LLM now sees them, so it can use the REAL
    # values instead of inventing its own.
    earlier = "\n".join(
        f"- {item['action']}: {item['observation']}"
        for item in state["observations"]
    ) or "(none yet)"

    response = llm_client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "user",
                "content": (
                    f"User request: {state['user_request']}\n\n"
                    f"Results from tools so far:\n{earlier}\n\n"
                    f"Do only this task and answer briefly:\n{task}\n\n"
                    "Rules:\n"
                    "- Never invent passwords, random numbers "
                    "or the current time.\n"
                    "- Use those only if they appear in the "
                    "tool results above.\n"
                    "- If you are not sure a place exists, "
                    "leave it out."
                )
            }
        ]
    )

    return response.choices[0].message.content.strip()


async def execute_action(
    tool,
    args,
    task,
    state,
    client
):

    """
    Returns (ok, text).
    ok is True if it worked, False if it failed.
    """

    try:

        if tool == "NONE":
            return True, answer_directly(task, state)

        result = await execute_tool(
            client,
            tool,
            args
        )

        if hasattr(result, "content") and result.content:
            return True, result.content[0].text

        return True, str(result)

    except Exception as error:

        return False, f"Error: {error}"
