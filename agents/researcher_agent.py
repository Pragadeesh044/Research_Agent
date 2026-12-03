from state import ResearchState
from tools.search_tool import search_web
from utils.logger import log

def researcher_agent(
    state: ResearchState
):

    log(
    "Researcher",
    f"Searching topic: {state['query']}"
)
    notes = search_web(
        state["query"]
    )

    if not notes:

        notes = [
            {
                "title": "No Results",
                "url": "",
                "snippet":
                "Search provider returned no results."
            }
        ]

    return {
        "research_notes": notes
    }