"""
Integration tests — run with mocks (USE_MOCK_LLM=true, USE_MOCK_SEARCH=true).
"""
import os
os.environ["USE_MOCK_LLM"] = "true"
os.environ["USE_MOCK_SEARCH"] = "true"
os.environ["CHROMA_PERSIST_DIR"] = "/tmp/chroma_test"

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_research_returns_run_id():
    r = client.post("/research", json={"query": "What is quantum computing?"})
    assert r.status_code == 202
    data = r.json()
    assert "run_id" in data
    assert data["status"] == "queued"


def test_status_unknown_run():
    r = client.get("/status/nonexistent-id")
    assert r.status_code == 404


def test_full_agent_run():
    """Invoke graph directly and verify final_report structure."""
    import uuid
    from app.agent.graph import compiled_graph

    initial = {
        "run_id": str(uuid.uuid4()),
        "query": "Explain transformer attention mechanisms",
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
    result = compiled_graph.invoke(initial)

    assert result["status"] == "completed"
    assert result["final_report"] is not None
    assert "report_markdown" in result["final_report"]
    assert len(result["final_report"]["report_markdown"]) > 50


def test_planner_node():
    from app.agent.nodes.planner import planner_node

    state = {
        "run_id": "test",
        "query": "History of the internet",
        "retry_count": 0,
        "critic_feedback": "",
    }
    out = planner_node(state)
    assert "plan" in out
    assert len(out["plan"]) >= 1


def test_critic_router_retry():
    from app.agent.nodes.critic import critic_router

    state_retry = {"status": "needs_retry"}
    state_done = {"status": "critic_passed"}
    assert critic_router(state_retry) == "planner"
    assert critic_router(state_done) == "finalize"
