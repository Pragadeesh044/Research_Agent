# from typing import Literal
# from pydantic import BaseModel


# class ReviewDecision(BaseModel):

#     verdict: Literal[
#         "APPROVED",
#         "NEEDS_REVISION"
#     ]

#     feedback: str


from typing import Literal
from pydantic import BaseModel, Field


class ReviewDecision(BaseModel):
    verdict: Literal["APPROVED", "NEEDS_REVISION"] = Field(
        description="APPROVED only if all checks pass; otherwise NEEDS_REVISION."
    )
    feedback: str = Field(
        default="",
        description="Empty string if APPROVED. If NEEDS_REVISION, 1-3 short bullet points of exact fixes needed."
    )