# src/main/python/com/marmara/rag/pipeline/impl/HeuristicQueryWriter.py

import re
from typing import Set, List, Dict, Optional
from com.marmara.rag.pipeline.interfaces.IQueryWriter import IQueryWriter

class HeuristicQueryWriter(IQueryWriter):
    """
    Converts natural language questions into clean query tokens.
    Removes stopwords and punctuation. No boosting.
    """

    def __init__(
        self,
        stopwords: Set[str],
        max_terms=10,
    ):
        self.stopwords=set(stopwords)
        self.max_terms: int = max_terms

    def write(self, question: str) -> List[str]:
        result: List[str] = []
        unique: Dict[str, None] = {}

        # 1. Tokenize ve küçük harf
        tokens=re.split(r"\W+", question.lower())

        for token in tokens:
            token=token.strip()

            # 2. Stopword ve uzunluk kontrolü
            if len(token) <= 1 or token in self.stopwords:
                continue

            # 3. Basit kök bulma (Stemming)
            token=self._simple_stem(token)
            
            # Unique olarak ekle
            unique[token] = None

        # Maksimum terim sayısına kadar al
        for idx, term in enumerate(unique):
            if idx >= self.max_terms:
                break
            result.append(term)

        return result

    def _simple_stem(self, token: str) -> str:
        # Basit İngilizce suffix silici (Türkçe için değiştirilebilir ama şimdilik kalsın)
        if token.endswith("ing") and len(token) > 4:
            return token[:-3]
        if token.endswith("ed") and len(token) > 3:
            return token[:-2]
        if token.endswith("s") and len(token) > 2:
            return token[:-1]
        return token