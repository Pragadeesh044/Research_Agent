from state import ResearchState
from models.ollama_models import writing_model

def writer_agent(
    state: ResearchState
):

    prompt = f"""
    User Request:
    {state['query']}

    Research Notes:
    {state['research_notes']}

    Write a concise answer based on the research.
    """

    response = writing_model.invoke(prompt)

    return {
        "draft": response.content
    }