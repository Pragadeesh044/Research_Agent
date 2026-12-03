# from typing import TypedDict


# class ResearchState(TypedDict):

#     query: str

#     plan: str

#     is_simple: bool

#     research_notes: list

#     draft: str

#     review_feedback: str

#     is_approved: bool

#     revision_count: int

#     retry_exhausted: bool

#     final_output: str
from typing import TypedDict


class ResearchState(TypedDict, total=False):
    query: str
    plan: str
    research_notes: str
    draft: str
    is_approved: bool
    review_feedback: str
    revision_count: int
    final_output: str