# src/rag/pipeline/impl/heuristic_query_writer.py

import re
from typing import Set, List, Dict, Optional
from rag.pipeline.interfaces.IQueryWriter import IQueryWriter
from rag.model.intent import Intent


class HeuristicQueryWriter(IQueryWriter):
    """
    Converts natural language questions into keyword query terms.
    """

    def __init__(
        self,
        stopwords: Set[str],
        intent_boosters: Dict[Intent, Set[str]],
        max_terms: int,
    ):
        self.stopwords: Set[str] = set(stopwords)
        self.intent_boosters: Dict[Intent, Set[str]] = intent_boosters
        self.max_terms: int = max_terms

    def write(self, question: str, intent: Optional[Intent]) -> List[str]:
        result: List[str] = []
        unique: Dict[str, None] = {}

        # Add intent boosters
        if intent and intent in self.intent_boosters:
            for booster in self.intent_boosters[intent]:
                unique[booster] = None

        # Tokenize
        tokens = re.split(r"\W+", question.lower())

        for token in tokens:
            token = token.strip()

            if len(token) <= 1 or token in self.stopwords:
                continue

            token = self._simple_stem(token)
            unique[token] = None

        # Top-N limit
        for idx, term in enumerate(unique):
            if idx >= self.max_terms:
                break
            result.append(term)

        return result

    def _simple_stem(self, token: str) -> str:
        if token.endswith("ing") and len(token) > 4:
            return token[:-3]
        if token.endswith("ed") and len(token) > 3:
            return token[:-2]
        if token.endswith("s") and len(token) > 2:
            return token[:-1]
        return token
