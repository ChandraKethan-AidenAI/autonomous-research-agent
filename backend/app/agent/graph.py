"""
LangGraph agent graph assembly.

Flow:
  START
    → memory_lookup
    → planner
    → web_search
    → code_executor
    → memory_save
    → report_writer
    → critic ──(score < threshold & retries left)──→ planner  [retry loop]
              └─(score OK or max retries)──────────→ finalize
    → END
"""
from __future__ import annotations

import logging
from typing import Any

from langgraph.graph import StateGraph, END

from app.agent.state import AgentState
from app.agent.nodes import (
    planner_node,
    web_search_node,
    code_executor_node,
    memory_lookup_node,
    memory_save_node,
    report_writer_node,
    critic_node,
    critic_router,
)

logger = logging.getLogger(__name__)


def finalize_node(state: AgentState) -> dict:
    """Package draft_report into structured final_report."""
    import datetime

    final: dict[str, Any] = {
        "run_id": state["run_id"],
        "query": state["query"],
        "report_markdown": state.get("draft_report", ""),
        "critic_score": state.get("critic_score", 0.0),
        "critic_feedback": state.get("critic_feedback", ""),
        "retries_used": state.get("retry_count", 0),
        "search_result_count": sum(
            len(sr.get("results", [])) for sr in state.get("search_results", [])
        ),
        "memory_hit_count": len(state.get("memory_hits", [])),
        "completed_at": datetime.datetime.utcnow().isoformat() + "Z",
    }
    return {"final_report": final, "status": "completed"}


def build_graph() -> StateGraph:
    graph = StateGraph(AgentState)

    # Register nodes
    graph.add_node("memory_lookup", memory_lookup_node)
    graph.add_node("planner", planner_node)
    graph.add_node("web_search", web_search_node)
    graph.add_node("code_executor", code_executor_node)
    graph.add_node("memory_save", memory_save_node)
    graph.add_node("report_writer", report_writer_node)
    graph.add_node("critic", critic_node)
    graph.add_node("finalize", finalize_node)

    # Edges
    graph.set_entry_point("memory_lookup")
    graph.add_edge("memory_lookup", "planner")
    graph.add_edge("planner", "web_search")
    graph.add_edge("web_search", "code_executor")
    graph.add_edge("code_executor", "memory_save")
    graph.add_edge("memory_save", "report_writer")
    graph.add_edge("report_writer", "critic")

    # Conditional retry loop
    graph.add_conditional_edges(
        "critic",
        critic_router,
        {
            "planner": "planner",   # retry
            "finalize": "finalize", # done
        },
    )

    graph.add_edge("finalize", END)
    return graph


# Compiled graph — import this in routes
compiled_graph = build_graph().compile()
