"""
Critic node: scores the draft report and decides whether to retry research.
Triggers a retry loop if score < threshold AND retries remaining.
"""
from __future__ import annotations

import json
import logging

from langsmith import traceable

from app.agent.state import AgentState
from app.config import settings
from app.llm.vertex import vertex_client

logger = logging.getLogger(__name__)


@traceable(name="critic")
def critic_node(state: AgentState) -> dict:
    query = state["query"]
    draft = state.get("draft_report", "")
    retry = state.get("retry_count", 0)

    prompt = f"""You are a critical research reviewer.
Evaluate the following draft report for the query: "{query}"

Draft:
{draft[:3000]}

Score on a scale 0.0–1.0 based on:
- Completeness: does it answer the query?
- Evidence quality: are findings backed by sources?
- Depth: is analysis substantive?
- Accuracy: any factual errors or contradictions?

Return JSON only:
{{"score": <float>, "feedback": "<1-2 sentences>", "needs_retry": <bool>}}
"""

    raw = vertex_client.generate(prompt, temperature=0.1)
    try:
        cleaned = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        result = json.loads(cleaned)
        score: float = float(result.get("score", 0.5))
        feedback: str = result.get("feedback", "")
    except (json.JSONDecodeError, ValueError) as exc:
        logger.warning("Critic parse failed: %s — raw: %s", exc, raw[:200])
        score = 0.5
        feedback = "Could not parse critic response."

    threshold = settings.CRITIC_CONFIDENCE_THRESHOLD
    max_retries = settings.MAX_RETRY_COUNT
    should_retry = score < threshold and retry < max_retries

    logger.info(
        "Critic: score=%.2f threshold=%.2f retry=%d/%d should_retry=%s",
        score, threshold, retry, max_retries, should_retry,
    )
    return {
        "critic_score": score,
        "critic_feedback": feedback,
        "retry_count": retry + 1 if should_retry else retry,
        "status": "needs_retry" if should_retry else "critic_passed",
    }


def critic_router(state: AgentState) -> str:
    """Conditional edge: route back to planner or forward to END."""
    if state["status"] == "needs_retry":
        return "planner"
    return "finalize"
