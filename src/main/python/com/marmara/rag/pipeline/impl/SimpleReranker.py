import re
from typing import List
from math import inf

class SimpleReranker(IReranker):

    def __init__(self, proximity_range: int = 15, proximity_bonus: float = 5.0, title_bonus: float = 3.0):
        self.proximity_range = proximity_range
        self.proximity_bonus = proximity_bonus
        self.title_bonus = title_bonus

    # ------------------------------------------------
    # Main entry
    # ------------------------------------------------
    def rerank(self, context: RagContext):
        hits = context.getRetrievedHits()
        if not hits:
            context.setRankedHits([])
            return

        terms = context.getQueryTerms()

        # Compute new score for each hit
        for hit in hits:
            text = hit.chunk.text.lower()
            title = (hit.chunk.title or "").lower()

            proximity_score = self.compute_proximity_score(text, terms)
            title_score = self.compute_title_bonus(title, terms)

            hit.score += proximity_score + title_score

        # Sort descending by final score
        hits_sorted = sorted(hits, key=lambda h: h.score, reverse=True)
        context.setRankedHits(hits_sorted)

    # ------------------------------------------------
    # Title Bonus
    # ------------------------------------------------
    def compute_title_bonus(self, title: str, terms: List[str]) -> float:
        if not title:
            return 0.0

        for term in terms:
            if term.lower() in title:
                return self.title_bonus

        return 0.0

    # ------------------------------------------------
    # Proximity Score
    # ------------------------------------------------
    def compute_proximity_score(self, text: str, terms: List[str]) -> float:
        positions = []

        for t in terms:
            for match in re.finditer(r"\b" + re.escape(t.lower()) + r"\b", text):
                positions.append(match.start())

        # early exit
        if len(positions) < 2:
            return 0.0

        positions.sort()
        min_dist = inf

        # Compute minimum distance between term occurrences
        for i in range(len(positions) - 1):
            min_dist = min(min_dist, positions[i + 1] - positions[i])

        if min_dist <= self.proximity_range:
            return self.proximity_bonus

        return 0.0
