from __future__ import annotations

import asyncio
import datetime
import logging
import uuid
from typing import Any

from fastapi import APIRouter, BackgroundTasks, HTTPException

from app.api.models import ResearchRequest, ResearchResponse, StatusResponse

logger = logging.getLogger(__name__)

router = APIRouter()

# In-memory run store: run_id → state dict.
# Replace with Redis in production.
_runs: dict[str, dict[str, Any]] = {}
_lock: asyncio.Lock | None = None


def _get_lock() -> asyncio.Lock:
    global _lock
    if _lock is None:
        _lock = asyncio.Lock()
    return _lock


async def _run_agent(run_id: str, query: str) -> None:
    try:
        from app.agent.graph import compiled_graph

        async with _get_lock():
            _runs[run_id]["status"] = "running"

        initial_state = {
            "run_id": run_id,
            "query": query,
            "plan": [],
            "memory_hits": [],
            "search_results": [],
            "code_results": [],
            "draft_report": "",
            "critic_score": 0.0,
            "critic_feedback": "",
            "retry_count": 0,
            "final_report": None,
            "status": "queued",
            "error": None,
        }

        loop = asyncio.get_running_loop()
        result = await loop.run_in_executor(
            None,
            lambda: compiled_graph.invoke(initial_state),
        )
        async with _get_lock():
            _runs[run_id].update(
                status="completed",
                final_report=result.get("final_report"),
                completed_at=datetime.datetime.utcnow().isoformat() + "Z",
            )
        logger.info("Run %s completed (score=%.2f)", run_id, result.get("critic_score", 0))
    except Exception as exc:
        logger.exception("Run %s failed: %s", run_id, exc)
        async with _get_lock():
            _runs[run_id].update(status="failed", error=str(exc))


@router.post("/research", response_model=ResearchResponse, status_code=202)
async def start_research(
    body: ResearchRequest,
    background_tasks: BackgroundTasks,
) -> ResearchResponse:
    run_id = str(uuid.uuid4())
    async with _get_lock():
        _runs[run_id] = {
            "run_id": run_id,
            "query": body.query,
            "status": "queued",
            "final_report": None,
            "error": None,
            "created_at": datetime.datetime.utcnow().isoformat() + "Z",
        }

    background_tasks.add_task(_run_agent, run_id, body.query)
    logger.info("Research run %s queued: %s", run_id, body.query)
    return ResearchResponse(run_id=run_id, status="queued")


@router.get("/status/{run_id}", response_model=StatusResponse)
async def get_status(run_id: str) -> StatusResponse:
    async with _get_lock():
        run = _runs.get(run_id)

    if run is None:
        raise HTTPException(status_code=404, detail=f"Run {run_id!r} not found.")

    return StatusResponse(
        run_id=run_id,
        status=run["status"],
        final_report=run.get("final_report"),
        error=run.get("error"),
    )
