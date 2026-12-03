# from langgraph.graph import (
#     StateGraph,
#     START,
#     END
# )

# from state import ResearchState

# from agents.planner_agent import (
#     planner_agent
# )

# from agents.researcher_agent import (
#     researcher_agent
# )

# from agents.writer_agent import (
#     writer_agent
# )

# from agents.reviewer_agent import (
#     reviewer_agent
# )

# from agents.polisher_agent import (
#     polisher_agent
# )

# builder = StateGraph(
#     ResearchState
# )

# builder.add_node(
#     "planner",
#     planner_agent
# )

# builder.add_node(
#     "researcher",
#     researcher_agent
# )

# builder.add_node(
#     "writer",
#     writer_agent
# )

# builder.add_node(
#     "reviewer",
#     reviewer_agent
# )

# builder.add_node(
#     "polisher",
#     polisher_agent
# )

# builder.add_edge(START, "planner")

# builder.add_edge("planner", "researcher")

# builder.add_edge("researcher", "writer")

# builder.add_edge("writer", "reviewer")

# builder.add_edge("reviewer", "polisher")

# builder.add_edge("polisher", END)

# graph= builder.compile()

from langgraph.graph import StateGraph, START, END
from state import ResearchState
from models.ollama_models import reasoning_model

from agents.planner_agent import planner_agent
from agents.researcher_agent import researcher_agent
from agents.writer_agent import writer_agent
from agents.reviewer_agent import create_reviewer_node
from agents.polisher_agent import polisher_agent

MAX_REVISIONS = 2
reviewer_node = create_reviewer_node(reasoning_model)


def route_after_review(state: ResearchState) -> str:
    if state.get("is_approved", False):
        return "polisher"
    if state.get("revision_count", 0) >= MAX_REVISIONS:
        return "polisher"
    return "writer"


builder = StateGraph(ResearchState)

builder.add_node("planner", planner_agent)
builder.add_node("researcher", researcher_agent)
builder.add_node("writer", writer_agent)
builder.add_node("reviewer", reviewer_node)
builder.add_node("polisher", polisher_agent)

builder.add_edge(START, "planner")
builder.add_edge("planner", "researcher")
builder.add_edge("researcher", "writer")
builder.add_edge("writer", "reviewer")

builder.add_conditional_edges(
    "reviewer",
    route_after_review,
    {
        "writer": "writer",
        "polisher": "polisher",
    },
)

builder.add_edge("polisher", END)

graph = builder.compile()