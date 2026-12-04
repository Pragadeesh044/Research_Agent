
"""Research agent with bounded tool execution and human approval."""

import json
from langchain_core.messages import (
    SystemMessage,
    HumanMessage,
    ToolMessage,
)

from langchain_core.runnables import RunnableConfig
from langgraph.types import interrupt
from models.ollama_models import reasoning_model
from tools.search_tool import tavily_search
from tools.local_notes import (
    save_research_note,
    search_local_notes,
)

from prompts.researcher_prompt import RESEARCHER_PROMPT
from state import ResearchState


# --------------------------------------------------
# TOOL REGISTRY
# --------------------------------------------------

TOOLS = {
    tool.name: tool
    for tool in (
        tavily_search,
        save_research_note,
        search_local_notes,
    )
}

MAX_TOOL_ROUNDS = 4


# --------------------------------------------------
# RESEARCHER NODE
# --------------------------------------------------

def researcher_agent(
    state: ResearchState,
    config: RunnableConfig,
):
    print("[RESEARCHER] Starting research...", flush=True)

    messages = state.get("messages", [])

    # Initialize conversation only once.
    if not messages:
        messages = [
            SystemMessage(content=RESEARCHER_PROMPT),

            HumanMessage(
                content=f"""
                            Original User Query:
                            {state['query']}

                            Research Plan:
                            {state.get('plan', '')}

                            Query Classification:
                            {'Simple' if state.get('is_simple', False) else 'Complex'}
                            """
            ),
        ]

    # Check whether the tool-call budget is exhausted.
    tool_rounds = state.get("tool_rounds", 0)

    if tool_rounds >= MAX_TOOL_ROUNDS:
        print(
            "[RESEARCHER] Tool-call limit reached. "
            "Generating final research summary.",
            flush=True,
        )

        model = reasoning_model

    else:
        # Bind available tools to the LLM.
        model = reasoning_model.bind_tools(
            list(TOOLS.values())
        )

    # Invoke the model.
    response = model.invoke(
        messages,
        config=config,
    )

    # Log model decision.
    if getattr(response, "tool_calls", None):
        for call in response.tool_calls:
            print(
                f"[RESEARCHER] Tool selected: {call['name']}",
                flush=True,
            )
            print(
                f"[RESEARCHER] Arguments: {call['args']}",
                flush=True,
            )
    else:
        print(
            "[RESEARCHER] Research completed. "
            "Preparing findings for Writer.",
            flush=True,
        )

    # Preserve initial messages and append the model response.
    updates = {
        "messages": [*messages, response]
    }

    # If no more tools are requested, prepare research notes.
    if not getattr(response, "tool_calls", None):

        evidence = []

        for message in messages:
            if isinstance(message, ToolMessage):
                evidence.append(
                    str(message.content)
                )

        research_notes = f"""
RESEARCH SUMMARY:

{response.content}

COLLECTED TOOL EVIDENCE:

{chr(10).join(evidence) if evidence else 'No external tool evidence collected.'}
"""

        updates["research_notes"] = research_notes

    return updates


# --------------------------------------------------
# ROUTING
# --------------------------------------------------

def route_research(state: ResearchState) -> str:

    messages = state.get("messages", [])

    if not messages:
        return "writer"

    last_message = messages[-1]

    # Prevent additional tool execution after the limit.
    if state.get("tool_rounds", 0) >= MAX_TOOL_ROUNDS:
        return "writer"

    if getattr(last_message, "tool_calls", None):
        return "approval"

    return "writer"


# --------------------------------------------------
# HUMAN APPROVAL NODE
# --------------------------------------------------

def approval_node(state: ResearchState):

    messages = state.get("messages", [])

    if not messages:
        return {"approved_calls": []}

    calls = getattr(messages[-1], "tool_calls", [])

    approved = []

    for call in calls:

        decision = interrupt({
            "name": call["name"],
            "args": call["args"],
            "id": call["id"],
        })

        action = (
            decision.get("action")
            if isinstance(decision, dict)
            else None
        )

        args = (
            decision.get("args")
            if action == "edit"
            else call["args"]
        )

        if (
            action in ("approve", "edit")
            and call["name"] in TOOLS
            and isinstance(args, dict)
        ):

            try:
                TOOLS[call["name"]].args_schema.model_validate(
                    args
                )

                approved.append({
                    **call,
                    "args": args,
                })

                continue

            except Exception as exc:
                feedback = f"Invalid arguments: {exc}"

        else:
            feedback = (
                decision.get("feedback", "Not approved")
                if isinstance(decision, dict)
                else "Not approved"
            )

        # Preserve rejected tool call so the LLM receives feedback.
        approved.append({
            **call,
            "rejection": feedback,
        })

    return {
        "approved_calls": approved
    }


# --------------------------------------------------
# TOOL EXECUTION NODE
# --------------------------------------------------

def execute_tools(
    state: ResearchState,
    config: RunnableConfig,
):

    results = []

    for call in state.get("approved_calls", []):

        tool_name = call["name"]

        print(
            f"[TOOL START] {tool_name}",
            flush=True,
        )

        try:

            if "rejection" in call:

                output = (
                    "Tool not executed. "
                    f"Human feedback: {call['rejection']}"
                )

                print(
                    f"[TOOL REJECTED] {tool_name}",
                    flush=True,
                )

            else:

                output = TOOLS[tool_name].invoke(
                    call["args"],
                    config=config,
                )

                print(
                    f"[TOOL END] {tool_name}",
                    flush=True,
                )

            content = (
                output
                if isinstance(output, str)
                else json.dumps(
                    output,
                    ensure_ascii=False,
                    default=str,
                )
            )

        except Exception as exc:

            content = f"Tool execution failed: {exc}"

            print(
                f"[TOOL ERROR] {tool_name}: {exc}",
                flush=True,
            )

        print(
            f"[TOOL OUTPUT] {content[:300]}",
            flush=True,
        )

        results.append(
            ToolMessage(
                content=content,
                tool_call_id=call["id"],
                name=tool_name,
            )
        )

    return {
        "messages": results,
        "approved_calls": [],
        "tool_rounds": state.get("tool_rounds", 0) + 1,
    }
