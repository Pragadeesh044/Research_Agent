from langgraph.graph import StateGraph, START, END
from state import ResearchState
from langchain_core.runnables import RunnableConfig
import inspect

def traced(name, fn):
    def node(state: ResearchState, config: RunnableConfig):
        print(f"[GRAPH] Running {name}", flush=True)
        return fn(state, config) if "config" in inspect.signature(fn).parameters else fn(state)
    return node

from models.ollama_models import reasoning_model

from agents.planner_agent import planner_agent
from agents.researcher_agent import researcher_agent, approval_node, execute_tools, route_research
from langgraph.checkpoint.memory import MemorySaver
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

builder.add_node("planner", traced("planner", planner_agent))
builder.add_node("researcher", traced("researcher", researcher_agent))
builder.add_node("writer", traced("writer", writer_agent))
builder.add_node("reviewer", traced("reviewer", reviewer_node))
builder.add_node("polisher", traced("polisher", polisher_agent))


builder.add_edge(START, "planner")
builder.add_edge("planner", "researcher")
builder.add_node("approval", traced("approval", approval_node))
builder.add_node("execute_tools", traced("execute_tools", execute_tools))
builder.add_conditional_edges("researcher", route_research, {"approval": "approval", "writer": "writer"})
builder.add_edge("approval", "execute_tools")
builder.add_edge("execute_tools", "researcher")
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

graph = builder.compile(checkpointer=MemorySaver())

