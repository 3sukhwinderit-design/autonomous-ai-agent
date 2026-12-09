import json
import re
import time

from state import (
    create_state,
    add_task,
    add_action,
    record_observation,
    add_result,
    all_tasks_completed,
    next_step,
    can_continue,
    finish
)

from task_planner import decompose_task


def parse_decision(decision):

    """
    Reads the planner's three lines:
    TASK_ID / TOOL / ARGS

    Returns (task_id, tool, args).
    args is None if the JSON was not valid.
    """

    task_id = None
    tool = None
    args = {}

    for line in decision.splitlines():

        line = line.strip()

        if line.startswith("TASK_ID:"):

            match = re.search(r"\d+", line)

            if match:
                task_id = int(match.group())

        elif line.startswith("TOOL:"):

            tool = line[5:].strip()

        elif line.startswith("ARGS:"):

            text = line[5:].strip() or "{}"

            try:
                args = json.loads(text)
            except json.JSONDecodeError:
                args = None

            if args is not None and not isinstance(args, dict):
                args = None

    return task_id, tool, args


def record_failure(state, tool, message):

    add_action(state, tool or "none")
    record_observation(state, tool or "none", message)
    add_result(state, message)


def call_planner_with_retry(planner, state, tools, tries=3):

    # CHANGE: if the LLM is slow or fails, try again
    # a few times BEFORE using up a loop step.
    for attempt in range(1, tries + 1):

        try:
            return planner(state, tools)

        except Exception as error:

            print(f"Planner attempt {attempt} failed: {error}")

            if attempt == tries:
                raise

            time.sleep(2)


async def run_agent_loop(
    user_request,
    planner,
    execute_action,
    format_answer,
    tools,
    client
):

    state = create_state(user_request)

    tool_names = {tool.name for tool in tools}

    # --------------------------------
    # Step 1: Decompose the goal
    # --------------------------------

    # CHANGE: tools are passed to the task planner
    for task in decompose_task(user_request, tools):
        add_task(state, task)

    print("\nTask Plan")
    print("---------")

    for number, item in enumerate(state["tasks"], start=1):
        print(f"{number}. {item['task']}")

    # --------------------------------
    # Step 2: Autonomous loop
    # --------------------------------

    while can_continue(state):

        print(f"\n--- Step {state['current_step'] + 1} ---")

        if all_tasks_completed(state):

            print("Planner Decision:")
            print("FINISH")

            finish(state, format_answer(state))
            break

        try:
            decision = call_planner_with_retry(
                planner,
                state,
                tools
            )

        except Exception as error:

            print("Planner failed:", error)

            record_failure(
                state,
                None,
                f"Error: planner failed: {error}"
            )
            next_step(state)
            continue

        print("Planner Decision:")
        print(decision)

        if decision.strip().upper() == "FINISH":

            finish(state, format_answer(state))
            break

        task_id, tool, args = parse_decision(decision)

        # --- Check 1: is the decision readable? ---

        if task_id is None or not tool or args is None:

            record_failure(
                state,
                tool,
                "Error: invalid planner decision. "
                "Use TASK_ID, TOOL and ARGS (valid JSON)."
            )
            next_step(state)
            continue

        # --- Check 2: is the task number real and pending? ---

        if task_id < 1 or task_id > len(state["tasks"]):

            record_failure(
                state,
                tool,
                f"Error: task {task_id} does not exist."
            )
            next_step(state)
            continue

        item = state["tasks"][task_id - 1]

        if item["status"] != "pending":

            record_failure(
                state,
                tool,
                f"Error: task {task_id} is already completed."
            )
            next_step(state)
            continue

        # --- Check 3: is the tool real? ---

        if tool != "NONE" and tool not in tool_names:

            record_failure(
                state,
                tool,
                f"Error: tool '{tool}' does not exist."
            )
            next_step(state)
            continue

        # --------------------------------
        # Execute
        # --------------------------------

        state["current_task"] = item["task"]

        ok, observation = await execute_action(
            tool,
            args,
            item["task"],
            state,
            client
        )

        print("Observation:", observation)

        add_action(state, tool)
        record_observation(state, tool, observation)
        add_result(state, observation)

        if ok:
            item["status"] = "completed"
            print("completed")

        next_step(state)

    # If we ran out of steps, still give an answer.
    if not state["finished"]:

        try:
            answer = format_answer(state)
        except Exception as error:
            answer = f"Could not write the final answer: {error}"

        finish(state, answer)

    return state
