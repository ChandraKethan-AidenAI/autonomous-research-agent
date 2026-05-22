"""
Web search node: runs all "search" subtasks from the plan.
"""
from __future__ import annotations

import logging

from langsmith import traceable

from app.agent.state import AgentState, SearchResult
from app.tools.search import web_search

logger = logging.getLogger(__name__)


@traceable(name="web_search")
def web_search_node(state: AgentState) -> dict:
    search_tasks = [t for t in state.get("plan", []) if t["type"] == "search"]

    if not search_tasks:
        logger.info("No search tasks in plan, skipping web_search node.")
        return {"status": "search_skipped"}

    results: list[SearchResult] = []
    for task in search_tasks:
        logger.info("Searching: %s", task["query"])
        hits = web_search(task["query"])
        results.append(
            SearchResult(
                task_id=task["id"],
                query=task["query"],
                results=hits,
            )
        )
        task["status"] = "done"

    logger.info("web_search completed %d tasks, %d total results",
                len(results), sum(len(r["results"]) for r in results))
    return {
        "search_results": results,
        "status": "search_done",
    }
