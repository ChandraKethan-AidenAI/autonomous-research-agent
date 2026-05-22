"""
ChromaDB memory tool. Persists research findings across runs.
Embeddings use Chroma's default (sentence-transformers/all-MiniLM-L6-v2).
"""
from __future__ import annotations

import hashlib
import json
from typing import Any

import chromadb
from chromadb.config import Settings as ChromaSettings

from app.config import settings


def _get_collection() -> chromadb.Collection:
    client = chromadb.PersistentClient(
        path=settings.CHROMA_PERSIST_DIR,
        settings=ChromaSettings(anonymized_telemetry=False),
    )
    return client.get_or_create_collection(
        name=settings.CHROMA_COLLECTION,
        metadata={"hnsw:space": "cosine"},
    )


def store_findings(run_id: str, query: str, findings: list[dict[str, Any]]) -> None:
    collection = _get_collection()
    for i, finding in enumerate(findings):
        doc_id = hashlib.sha256(f"{run_id}-{i}".encode()).hexdigest()[:16]
        collection.upsert(
            ids=[doc_id],
            documents=[finding.get("content", str(finding))],
            metadatas=[
                {
                    "run_id": run_id,
                    "query": query,
                    "title": finding.get("title", ""),
                    "url": finding.get("url", ""),
                }
            ],
        )


def retrieve_similar(query: str, n_results: int = 5) -> list[dict[str, Any]]:
    collection = _get_collection()

    count = collection.count()
    if count == 0:
        return []

    results = collection.query(
        query_texts=[query],
        n_results=min(n_results, count),
        include=["documents", "metadatas", "distances"],
    )

    hits = []
    for doc, meta, dist in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    ):
        hits.append(
            {
                "content": doc,
                "metadata": meta,
                "similarity": round(1.0 - dist, 4),
            }
        )
    return hits
