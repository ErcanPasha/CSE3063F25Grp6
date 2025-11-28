# src/main/python/com/marmara/rag/pipeline/impl/SimpleReranker.py

import re
from typing import List

from com.marmara.rag.pipeline.interfaces.IReranker import IReranker
from com.marmara.rag.model.hit import Hit
from com.marmara.rag.stage import RagContext


class SimpleReranker(IReranker):

    def __init__(self, proximity_range: int = 15, proximity_bonus: float = 5.0, title_bonus: float = 3.0):
        self.proximity_range: int = proximity_range
        self.proximity_bonus: float = proximity_bonus
        self.title_bonus: float = title_bonus

    def rerank(self, context: RagContext) -> None:
        hits: List[Hit] = getattr(context, "retrieved_hits", [])

        if not hits:
            context.ranked_hits = []
            return

        terms: List[str] = getattr(context, "query_terms", [])

        for hit in hits:
            text: str = hit.chunk.text.lower()
            meta = hit.chunk.metadata or {}
            title: str = str(meta.get("title", "")).lower()

            proximity_score = self.compute_proximity_score(text, terms)
            title_score = self.compute_title_bonus(title, terms)

            hit.score += proximity_score + title_score

        context.ranked_hits = sorted(hits, key=lambda h: h.score, reverse=True)

    def compute_title_bonus(self, title: str, terms: List[str]) -> float:
        if not title:
            return 0.0
        return self.title_bonus if any(t.lower() in title for t in terms) else 0.0

    def compute_proximity_score(self, text: str, terms: List[str]) -> float:
        positions: List[int] = []

        for t in terms:
            for match in re.finditer(r"\b" + re.escape(t.lower()) + r"\b", text):
                positions.append(match.start())

        if len(positions) < 2:
            return 0.0

        positions.sort()
        min_dist = min(
            positions[i + 1] - positions[i]
            for i in range(len(positions) - 1)
        )

        return self.proximity_bonus if min_dist <= self.proximity_range else 0.0
