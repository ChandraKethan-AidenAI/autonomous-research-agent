from __future__ import annotations

from typing import Annotated, Any, Optional
from typing_extensions import TypedDict
import operator


class SubTask(TypedDict):
    id: str
    type: str       # "search" | "code" | "memory"
    query: str
    status: str     # "pending" | "done" | "failed"


class SearchResult(TypedDict):
    task_id: str
    query: str
    results: list[dict[str, Any]]


class CodeResult(TypedDict):
    task_id: str
    code: str
    output: str
    error: Optional[str]


class AgentState(TypedDict):
    run_id: str
    query: str

    # Planning
    plan: list[SubTask]

    # Execution results — use operator.add so LangGraph merges lists across nodes
    memory_hits: Annotated[list[dict], operator.add]
    search_results: Annotated[list[SearchResult], operator.add]
    code_results: Annotated[list[CodeResult], operator.add]

    # Reporting
    draft_report: str
    critic_score: float
    critic_feedback: str
    retry_count: int

    # Final
    final_report: Optional[dict[str, Any]]
    status: str
    error: Optional[str]
