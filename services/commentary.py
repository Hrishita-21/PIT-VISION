"""Grounded race commentary with an optional LangChain + FAISS index."""

from __future__ import annotations

import re
from typing import Iterable

import pandas as pd

try:
    from langchain_community.vectorstores import FAISS
    from langchain_core.documents import Document
    from langchain_core.embeddings import Embeddings
except Exception:  # Keep the interview demo usable if optional packages are absent.
    FAISS = None
    Document = None
    Embeddings = object


class TinyEmbeddings(Embeddings):
    """Small deterministic embedding so FAISS needs no external model key."""

    def _embed(self, text: str) -> list[float]:
        tokens = re.findall(r"[a-z0-9]+", text.lower())
        buckets = [0.0] * 32
        for token in tokens:
            buckets[hash(token) % len(buckets)] += 1.0
        norm = max(sum(value * value for value in buckets) ** 0.5, 1.0)
        return [value / norm for value in buckets]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._embed(text) for text in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._embed(text)


def _facts(telemetry: pd.DataFrame, pit_window_open: bool, predicted_loss: float) -> list[str]:
    latest = telemetry.iloc[-1]
    return [
        f"Lap {int(latest.lap)} is running on {latest.compound} tyres with stint age {int(latest.stint_lap)}.",
        f"Projected pace loss for lap {int(latest.lap) + 1} is {predicted_loss:.2f} seconds per lap.",
        f"Track position is P{int(latest.position)} at {latest.speed:.0f} km/h speed-trap pace.",
        "The pit window is open because the 1.5 seconds per lap decision line is crossed."
        if pit_window_open
        else "The pit window is not open; preserve track position and extend the stint.",
    ]


def build_context_index(telemetry: pd.DataFrame, pit_window_open: bool, predicted_loss: float):
    """Create a tiny FAISS index when the optional stack is installed."""
    facts = _facts(telemetry, pit_window_open, predicted_loss)
    if FAISS is None or Document is None:
        return facts, "token-overlap fallback"
    documents = [Document(page_content=fact) for fact in facts]
    return FAISS.from_documents(documents, TinyEmbeddings()), "LangChain + FAISS"


def _retrieve(index, query: str, facts: list[str]) -> Iterable[str]:
    if isinstance(index, list):
        query_words = set(re.findall(r"[a-z0-9]+", query.lower()))
        ranked = sorted(
            facts,
            key=lambda fact: len(query_words & set(re.findall(r"[a-z0-9]+", fact.lower()))),
            reverse=True,
        )
        return ranked[:3]
    return [doc.page_content for doc in index.similarity_search(query, k=3)]


def create_commentary(
    telemetry: pd.DataFrame,
    persona: str,
    pit_window_open: bool,
    predicted_loss: float,
) -> tuple[str, list[str], str]:
    """Retrieve race facts, then render one audience-specific overlay."""
    index, engine = build_context_index(telemetry, pit_window_open, predicted_loss)
    facts = _facts(telemetry, pit_window_open, predicted_loss)
    retrieved = list(_retrieve(index, "degradation pit strategy tyre position", facts))
    latest = telemetry.iloc[-1]
    if persona == "Analyst":
        message = (
            f"The {latest.compound.lower()} stint is now {int(latest.stint_lap)} laps old. "
            f"The model projects +{predicted_loss:.2f}s/lap next lap, so the undercut window is "
            f"{'open' if pit_window_open else 'not yet open'} against the 1.5s threshold."
        )
    elif persona == "Beginner":
        message = (
            f"The tyres are losing about {predicted_loss:.2f} seconds next lap. "
            f"{'A pit stop is now a strong option.' if pit_window_open else 'The team can stay out for now.'}"
        )
    else:
        message = (
            f"Tyres are fading by roughly {predicted_loss:.2f}s next lap — "
            f"{'box, box' if pit_window_open else 'keep pushing'}!"
        )
    return message, retrieved, engine
