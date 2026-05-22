"""
Planner node: breaks the research query into typed subtasks via LLM.
On retry, injects critic feedback so the plan improves.
"""
from __future__ import annotations

import json
import logging

from langsmith import traceable

from app.agent.state import AgentState, SubTask
from app.llm.vertex import vertex_client

logger = logging.getLogger(__name__)


@traceable(name="planner")
def planner_node(state: AgentState) -> dict:
    query = state["query"]
    retry = state.get("retry_count", 0)
    feedback = state.get("critic_feedback", "")

    retry_context = ""
    if retry > 0 and feedback:
        retry_context = f"\n\nPrevious attempt critique: {feedback}\nImprove the plan accordingly."

    prompt = f"""You are a research planning agent.
Break the following research query into 2–5 concrete subtasks.
Each subtask must have a type: "search" (web search) or "code" (Python snippet to run).

Query: {query}{retry_context}

Return a JSON array only, no prose. Schema per item:
{{"id": "t1", "type": "search"|"code", "query": "<search query or Python code>", "status": "pending"}}
"""

    raw = vertex_client.generate(prompt)
    try:
        # Strip markdown fences if present
        cleaned = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        tasks: list[SubTask] = json.loads(cleaned)
        # Ensure required fields
        for i, t in enumerate(tasks):
            t.setdefault("id", f"t{i + 1}")
            t.setdefault("status", "pending")
    except json.JSONDecodeError as exc:
        logger.warning("Planner JSON parse failed: %s — raw: %s", exc, raw[:200])
        tasks = [
            SubTask(id="t1", type="search", query=query, status="pending"),
        ]

    logger.info("Planner produced %d subtasks (retry=%d)", len(tasks), retry)
    return {
        "plan": tasks,
        "status": "planning_done",
        # Reset results on retry so stale data doesn't bleed in
        "search_results": [],
        "code_results": [],
        "draft_report": "",
    }
