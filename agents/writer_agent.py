# from langchain_core.runnables import RunnableConfig
# from state import ResearchState
# from models.ollama_models import writing_model
# from utils.logger import log
# def writer_agent(
#     state: ResearchState, config: RunnableConfig
# ):

#     log(
#     "Writer",
#     f"Using {len(state['research_notes'])} notes"
#     )
#     prompt = f"""
#     User Request:
#     {state['query']}

#     Research Notes:
#     {state['research_notes']}

#     Write a concise answer based on the research.
#     """

#     response = writing_model.invoke(prompt, config=config)

#     return {
#         "draft": response.content
#     }



from langchain_core.runnables import RunnableConfig
from langchain_core.messages import SystemMessage, HumanMessage

from state import ResearchState
from models.ollama_models import writing_model
from prompts.writer_prompt import WRITER_PROMPT
from utils.logger import log


def writer_agent(
    state: ResearchState,
    config: RunnableConfig
):

    log(
        "Writer",
        f"Revision: {state.get('revision_count', 0)}"
    )

    messages = [
        SystemMessage(content=WRITER_PROMPT),
        HumanMessage(
            content=f"""
Original User Query:
{state['query']}

Research Notes:
{state.get('research_notes', '')}

Previous Draft:
{state.get('draft', 'Not available')}

Reviewer Feedback:
{state.get('review_feedback', 'No feedback')}
"""
        )
    ]

    response = writing_model.invoke(
        messages,
        config=config
    )

    return {
        "draft": response.content
    }
