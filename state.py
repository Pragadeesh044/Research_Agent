from typing import TypedDict, Annotated
from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages

class ResearchState(TypedDict, total=False):
    query: str
    plan: str
    is_simple: bool
    research_notes: str
    draft: str
    is_approved: bool
    review_feedback: str
    revision_count: int
    final_output: str
    messages: Annotated[list[AnyMessage], add_messages]
    tool_rounds: int
    approved_calls: list[dict]
