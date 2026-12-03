from state import ResearchState
from tools.search_tool import search_web


def researcher_agent(
    state: ResearchState
):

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