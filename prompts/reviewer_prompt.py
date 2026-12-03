# REVIEWER_PROMPT = """
# You are a strict research quality reviewer.
# Evaluate the Draft against the User Query.
# Approve ONLY if:
# 1. It directly answers all parts of the query.
# 2. Claims are grounded in the provided Research Notes (no hallucinations).
# 3. It is clear and well-structured.

# If it fails any check, set NEEDS_REVISION and give brief, specific fixes.
# """
from schemas.reviewer_schema import ReviewDecision

REVIEWER_SYSTEM_PROMPT = """You are a strict research reviewer. Check the Draft against the User Query and Research Notes.

Approve ONLY if ALL three rules pass:
1. Completeness: Answers every part of the User Query.
2. Grounding: Every claim is supported by the Research Notes (no invented facts).
3. Clarity: Clear, logical, and well-structured.

Rules for your response:
- If all 3 pass: verdict = "APPROVED", feedback = ""
- If any fail: verdict = "NEEDS_REVISION", feedback = concise bullet points listing only what to fix (under 60 words).
- Do not rewrite the draft yourself."""

REVIEWER_USER_TEMPLATE = """User Query:
{query}

Research Notes:
{research_notes}

Draft to Review:
{draft}"""