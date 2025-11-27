import re
from typing import List
from math import inf

# DOĞRU IMPORT:
from com.marmara.rag.pipeline.interface import IReranker

class SimpleReranker(IReranker):

    def __init__(self, proximity_range: int = 15, proximity_bonus: float = 5.0, title_bonus: float = 3.0):
        self.proximity_range = proximity_range
        self.proximity_bonus = proximity_bonus
        self.title_bonus = title_bonus

    def rerank(self, context):
        # Python portunda context üzerinden verilere erişim (getter/setter yerine doğrudan attribute olabilir)
        # Eğer context.getRetrievedHits() metodu yoksa context.retrieved_hits kullanılır.
        # Java kodunuzda getter vardı, burada attribute varsayıyoruz:
        hits = getattr(context, 'retrieved_hits', [])
        
        if not hits:
            # context.setRankedHits([])
            context.ranked_hits = []
            return

        # terms = context.getQueryTerms()
        terms = getattr(context, 'query_terms', [])

        # Compute new score for each hit
        for hit in hits:
            text = hit.chunk.text.lower()
            # Metadata kontrolü
            meta = hit.chunk.metadata or {}
            title = str(meta.get("title", "")).lower()

            proximity_score = self.compute_proximity_score(text, terms)
            title_score = self.compute_title_bonus(title, terms)

            hit.score += proximity_score + title_score

        # Sort descending by final score
        hits_sorted = sorted(hits, key=lambda h: h.score, reverse=True)
        # context.setRankedHits(hits_sorted)
        context.ranked_hits = hits_sorted

    def compute_title_bonus(self, title: str, terms: List[str]) -> float:
        if not title:
            return 0.0

        for term in terms:
            if term.lower() in title:
                return self.title_bonus

        return 0.0

    def compute_proximity_score(self, text: str, terms: List[str]) -> float:
        positions = []

        for t in terms:
            for match in re.finditer(r"\b" + re.escape(t.lower()) + r"\b", text):
                positions.append(match.start())

        if len(positions) < 2:
            return 0.0

        positions.sort()
        min_dist = inf

        for i in range(len(positions) - 1):
            min_dist = min(min_dist, positions[i + 1] - positions[i])

        if min_dist <= self.proximity_range:
            return self.proximity_bonus

        return 0.0