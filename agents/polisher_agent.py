from state import ResearchState


def polisher_agent(
    state: ResearchState
):

    return {
        "final_output": state["draft"]
    }

