from pydantic import BaseModel, Field


class PlannerOutput(BaseModel):

    plan: str = Field()

    is_simple: bool = Field()