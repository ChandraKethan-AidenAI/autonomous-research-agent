"""
Web search tool. Backends: Tavily (preferred) → SerpAPI → mock.
"""
from __future__ import annotations

import json
from typing import Any

from app.config import settings


def web_search(query: str, max_results: int = 5) -> list[dict[str, Any]]:
    if settings.USE_MOCK_SEARCH:
        return _mock_search(query, max_results)

    if settings.TAVILY_API_KEY:
        return _tavily_search(query, max_results)

    if settings.SERPAPI_KEY:
        return _serpapi_search(query, max_results)

    raise RuntimeError("No search backend configured. Set TAVILY_API_KEY or SERPAPI_KEY.")


def _tavily_search(query: str, max_results: int) -> list[dict]:
    from tavily import TavilyClient

    client = TavilyClient(api_key=settings.TAVILY_API_KEY)
    response = client.search(query=query, max_results=max_results)
    return [
        {
            "title": r.get("title", ""),
            "url": r.get("url", ""),
            "content": r.get("content", ""),
            "score": r.get("score", 0.0),
        }
        for r in response.get("results", [])
    ]


def _serpapi_search(query: str, max_results: int) -> list[dict]:
    from serpapi import GoogleSearch

    params = {
        "q": query,
        "api_key": settings.SERPAPI_KEY,
        "num": max_results,
    }
    results = GoogleSearch(params).get_dict()
    return [
        {
            "title": r.get("title", ""),
            "url": r.get("link", ""),
            "content": r.get("snippet", ""),
            "score": 1.0,
        }
        for r in results.get("organic_results", [])[:max_results]
    ]


def _mock_search(query: str, max_results: int) -> list[dict]:
    return [
        {
            "title": f"Mock Result {i + 1}: {query}",
            "url": f"https://mock-source.example.com/{i + 1}",
            "content": (
                f"This is mock content for query '{query}'. "
                f"Result {i + 1} contains relevant information about the topic."
            ),
            "score": round(1.0 - i * 0.1, 1),
        }
        for i in range(min(max_results, 3))
    ]
