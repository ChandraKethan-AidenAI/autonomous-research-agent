"""
Memory store node: two roles depending on position in graph.
- lookup: called BEFORE planner — retrieves existing findings from ChromaDB.
- save:   called AFTER execution — persists new findings to ChromaDB.
"""
from __future__ import annotations

import logging

from langsmith import traceable

from app.agent.state import AgentState
from app.tools.memory import retrieve_similar, store_findings

logger = logging.getLogger(__name__)


@traceable(name="memory_lookup")
def memory_lookup_node(state: AgentState) -> dict:
    query = state["query"]
    hits = retrieve_similar(query, n_results=5)
    if hits:
        logger.info("Memory lookup: %d hits for query '%s'", len(hits), query)
    else:
        logger.info("Memory lookup: no prior findings for '%s'", query)
    return {
        "memory_hits": hits,
        "status": "memory_lookup_done",
    }


@traceable(name="memory_save")
def memory_save_node(state: AgentState) -> dict:
    run_id = state["run_id"]
    query = state["query"]

    all_findings: list[dict] = []
    for sr in state.get("search_results", []):
        all_findings.extend(sr.get("results", []))

    if all_findings:
        store_findings(run_id=run_id, query=query, findings=all_findings)
        logger.info("Memory save: stored %d findings for run %s", len(all_findings), run_id)
    else:
        logger.info("Memory save: nothing to store for run %s", run_id)

    return {"status": "memory_saved"}
