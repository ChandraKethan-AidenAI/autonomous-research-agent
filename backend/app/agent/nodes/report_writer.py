"""
Report writer node: synthesizes all gathered data into a structured markdown report.
"""
from __future__ import annotations

import json
import logging

from langsmith import traceable

from app.agent.state import AgentState
from app.llm.vertex import vertex_client

logger = logging.getLogger(__name__)


@traceable(name="report_writer")
def report_writer_node(state: AgentState) -> dict:
    query = state["query"]
    search_results = state.get("search_results", [])
    code_results = state.get("code_results", [])
    memory_hits = state.get("memory_hits", [])
    feedback = state.get("critic_feedback", "")
    retry = state.get("retry_count", 0)

    # Build evidence summary for the prompt
    evidence_parts: list[str] = []

    if memory_hits:
        evidence_parts.append("=== Prior Memory Hits ===")
        for h in memory_hits:
            evidence_parts.append(f"- [{h['metadata'].get('title', 'Cached')}] {h['content'][:300]}")

    for sr in search_results:
        evidence_parts.append(f"\n=== Web Search: {sr['query']} ===")
        for r in sr["results"]:
            evidence_parts.append(f"- [{r.get('title','')}]({r.get('url','')}) {r.get('content','')[:300]}")

    for cr in code_results:
        evidence_parts.append(f"\n=== Code Output ===\n```\n{cr['output'][:500]}\n```")
        if cr.get("error"):
            evidence_parts.append(f"Error: {cr['error'][:200]}")

    evidence = "\n".join(evidence_parts) or "No evidence gathered."

    retry_context = f"\n\nPrevious attempt received this critique: {feedback}\nAddress these gaps." if retry > 0 and feedback else ""

    prompt = f"""You are a senior research analyst. Write a structured markdown report.

Query: {query}{retry_context}

Evidence:
{evidence}

Report must include:
1. Executive Summary (2-3 sentences)
2. Key Findings (bullet list)
3. Detailed Analysis (paragraphs)
4. Limitations & Gaps
5. Conclusion
6. Sources (list URLs)

Write in markdown. Be factual, cite sources inline.
"""

    draft = vertex_client.generate(prompt, temperature=0.3)
    logger.info("Report writer produced %d chars (retry=%d)", len(draft), retry)
    return {
        "draft_report": draft,
        "status": "report_drafted",
    }
