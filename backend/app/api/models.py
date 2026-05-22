from __future__ import annotations

from typing import Any, Optional
from pydantic import BaseModel, Field


class ResearchRequest(BaseModel):
    query: str = Field(..., min_length=5, max_length=1000)


class ResearchResponse(BaseModel):
    run_id: str
    status: str
    message: str = "Research started. Poll /status/{run_id} for results."


class StatusResponse(BaseModel):
    run_id: str
    status: str                        # queued | running | completed | failed
    final_report: Optional[dict[str, Any]] = None
    error: Optional[str] = None
