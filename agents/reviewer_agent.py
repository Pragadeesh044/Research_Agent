from langchain_core.runnables import RunnableConfig
# def reviewer_agent(state):
#     return {
#         "is_approved": True,
#         "review_feedback": ""
#     }

from langchain_core.messages import SystemMessage, HumanMessage
from schemas.reviewer_schema import ReviewDecision
from prompts.reviewer_prompt import REVIEWER_SYSTEM_PROMPT, REVIEWER_USER_TEMPLATE

MAX_REVISIONS = 2
MAX_NOTES_CHARS = 4500  # ~1,100-1,300 tokens to protect a 4k context window


def _truncate(value, limit: int) -> str:
    if not value:
        return ""
    if isinstance(value, list):
        text = "\n".join(str(item) for item in value)
    else:
        text = str(value)
    return text[:limit] + ("\n...[truncated]" if len(text) > limit else "")


def create_reviewer_node(llm):
    # temperature=0 reduces hallucinated verdicts and schema drift on 4B models
    structured_llm = llm.bind(temperature=0).with_structured_output(ReviewDecision)

    def reviewer_agent(state: dict, config: RunnableConfig) -> dict:
        revision_count = state.get("revision_count", 0)

        # Prevent infinite revision loops in LangGraph
        if revision_count >= MAX_REVISIONS:
            return {
                "is_approved": True,
                "review_feedback": "",
                "revision_count": revision_count,
            }

        query = state.get("query", "")
        notes = _truncate(state.get("research_notes", ""), MAX_NOTES_CHARS)
        draft = _truncate(state.get("draft", ""), 3000)

        messages = [
            SystemMessage(content=REVIEWER_SYSTEM_PROMPT),
            HumanMessage(
                content=REVIEWER_USER_TEMPLATE.format(
                    query=query,
                    research_notes=notes,
                    draft=draft,
                )
            ),
        ]

        try:
            decision: ReviewDecision = structured_llm.invoke(messages, config=config)
            is_approved = decision.verdict == "APPROVED"
            feedback = "" if is_approved else decision.feedback.strip()
        except Exception as e:
            # Safe fallback if the 4B model fails JSON schema generation
            return {
                "is_approved": False,
                "review_feedback": "Ensure all parts of the query are answered using only the research notes.",
                "revision_count": revision_count + 1,
            }

        return {
            "is_approved": is_approved,
            "review_feedback": feedback,
            "revision_count": revision_count if is_approved else revision_count + 1,
        }

    return reviewer_agent