from langchain_core.runnables import RunnableConfig
from pydantic import BaseModel
from langchain_core.messages import (
    HumanMessage,
    SystemMessage,
)

from state import ResearchState
from models.ollama_models import reasoning_model
from prompts.planner_prompt import (
    PLANNER_PROMPT
)
from utils.logger import log


def planner_agent(state):

    log(
        "Planner",
        f"Query: {state['query']}"
        )
    log(
        "Planner",
        "Started planning"
    )

    response = reasoning_model.invoke(...)

    log(
        "Planner",
        "Plan generated"
    )

    return {
        "plan": response.content
    }
class PlannerOutput(BaseModel):
    plan: str
    is_simple: bool


def planner_agent(
    state: ResearchState, config: RunnableConfig
):

    messages = [
        SystemMessage(
            content="""
You are a planning agent.

Return only:

{
  "plan": "...",
  "is_simple": true
}
"""
        ),
        HumanMessage(
            content=state["query"]
        )
    ]

    output = (
        reasoning_model
        .with_structured_output(
            PlannerOutput
        )
        .invoke(messages, config=config)
    )

    return {
        "plan": output.plan,
        "is_simple": output.is_simple
    }

