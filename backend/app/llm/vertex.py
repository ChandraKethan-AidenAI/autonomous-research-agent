"""
LLM client — Anthropic API (claude-sonnet-4-6).
GCP Vertex AI / Gemini kept below in comments; swap back by setting USE_ANTHROPIC=false.
"""
from __future__ import annotations

import json
from typing import Optional

from app.config import settings


class VertexClient:
    """Name kept for import compatibility. Backend is now Anthropic."""

    def __init__(self) -> None:
        self._client = None
        if not settings.USE_MOCK_LLM:
            self._init_anthropic()

    # ------------------------------------------------------------------
    # Anthropic backend
    # ------------------------------------------------------------------

    def _init_anthropic(self) -> None:
        import anthropic
        self._client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)

    def generate(self, prompt: str, temperature: float = 0.2) -> str:
        if settings.USE_MOCK_LLM:
            return self._mock_generate(prompt)

        message = self._client.messages.create(
            model=settings.ANTHROPIC_MODEL,
            max_tokens=4096,
            temperature=temperature,
            messages=[{"role": "user", "content": prompt}],
        )
        return message.content[0].text

    # ------------------------------------------------------------------
    # GCP Vertex AI / Gemini (commented out — re-enable by restoring below
    # and setting USE_MOCK_LLM=false + providing GCP credentials)
    # ------------------------------------------------------------------

    # def _init_real(self) -> None:
    #     import vertexai
    #     from vertexai.generative_models import GenerativeModel
    #     vertexai.init(
    #         project=settings.GOOGLE_CLOUD_PROJECT,
    #         location=settings.GOOGLE_CLOUD_LOCATION,
    #     )
    #     self._model = GenerativeModel(settings.VERTEX_MODEL)

    # def _generate_vertex(self, prompt: str, temperature: float = 0.2) -> str:
    #     from vertexai.generative_models import GenerationConfig
    #     response = self._model.generate_content(
    #         prompt,
    #         generation_config=GenerationConfig(temperature=temperature),
    #     )
    #     return response.text

    # ------------------------------------------------------------------
    # Mock responses (used when USE_MOCK_LLM=true)
    # ------------------------------------------------------------------

    def _mock_generate(self, prompt: str) -> str:
        p = prompt.lower()
        if "plan" in p and ("subtask" in p or "tasks" in p or "break" in p):
            return self._mock_plan(prompt)
        if "critic" in p or "evaluate" in p or "confidence" in p:
            return self._mock_critic()
        if "report" in p or "write" in p or "markdown" in p:
            return self._mock_report(prompt)
        return "Mock LLM response: no specific handler matched."

    def _mock_plan(self, prompt: str) -> str:
        query = _extract_between(prompt, "Query:", "\n") or "the research topic"
        return json.dumps([
            {"id": "t1", "type": "search", "query": f"overview of {query}", "status": "pending"},
            {"id": "t2", "type": "search", "query": f"recent developments in {query}", "status": "pending"},
            {"id": "t3", "type": "code", "query": "import datetime; print(datetime.datetime.utcnow().isoformat())", "status": "pending"},
        ])

    def _mock_critic(self) -> str:
        return json.dumps({
            "score": 0.82,
            "feedback": "Report covers main aspects. Could expand on recent developments.",
            "needs_retry": False,
        })

    def _mock_report(self, prompt: str) -> str:
        query = _extract_between(prompt, "Query:", "\n") or "the research topic"
        return f"""# Research Report: {query}

## Executive Summary
Mock research findings for: {query}

## Key Findings
1. Finding one — based on web search results
2. Finding two — based on memory hits
3. Finding three — derived from code execution

## Detailed Analysis
This section contains the detailed analysis of gathered data.

## Limitations & Gaps
Mock data used; real search results would improve coverage.

## Conclusion
Summary conclusion for {query}.

## Sources
- Source 1: https://example.com/1
- Source 2: https://example.com/2
"""


def _extract_between(text: str, start: str, end: str) -> Optional[str]:
    try:
        s = text.index(start) + len(start)
        e = text.index(end, s)
        return text[s:e].strip()
    except ValueError:
        return None


vertex_client = VertexClient()
