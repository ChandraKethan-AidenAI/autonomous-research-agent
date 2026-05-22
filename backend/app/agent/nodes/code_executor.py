"""
Code executor node: runs all "code" subtasks via Python REPL.
"""
from __future__ import annotations

import logging

from langsmith import traceable

from app.agent.state import AgentState, CodeResult
from app.tools.repl import execute_python

logger = logging.getLogger(__name__)


@traceable(name="code_executor")
def code_executor_node(state: AgentState) -> dict:
    code_tasks = [t for t in state.get("plan", []) if t["type"] == "code"]

    if not code_tasks:
        logger.info("No code tasks in plan, skipping code_executor node.")
        return {"status": "code_skipped"}

    results: list[CodeResult] = []
    for task in code_tasks:
        logger.info("Executing code task %s", task["id"])
        repl_result = execute_python(task["query"])
        results.append(
            CodeResult(
                task_id=task["id"],
                code=repl_result.code,
                output=repl_result.output,
                error=repl_result.error,
            )
        )
        task["status"] = "failed" if repl_result.error else "done"
        if repl_result.error:
            logger.warning("Code task %s failed: %s", task["id"], repl_result.error[:200])

    logger.info("code_executor completed %d tasks", len(results))
    return {
        "code_results": results,
        "status": "code_done",
    }
