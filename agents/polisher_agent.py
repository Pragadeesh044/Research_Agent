
from langchain_core.runnables import RunnableConfig
from langchain_core.messages import SystemMessage, HumanMessage

from state import ResearchState
from models.ollama_models import writing_model
from prompts.polisher_prompt import POLISHER_PROMPT
from utils.logger import log


def polisher_agent(
    state: ResearchState,
    config: RunnableConfig
):

    log("Polisher", "Preparing final response")

    messages = [
        SystemMessage(content=POLISHER_PROMPT),
        HumanMessage(
            content=f"""
Original User Query:
{state['query']}

Research Draft:
{state['draft']}

Review Approved:
{state.get('is_approved', False)}

Unresolved Review Feedback:
{state.get('review_feedback', '')}
"""
        )
    ]

    response = writing_model.invoke(
        messages,
        config=config
    )

    return {
        "final_output": response.content
    }
