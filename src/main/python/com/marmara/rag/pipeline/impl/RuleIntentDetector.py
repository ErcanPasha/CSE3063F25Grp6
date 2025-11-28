# src/main/python/com/marmara/rag/pipeline/impl/RuleIntentDetector.py

import re
from typing import Dict, Set, List

from com.marmara.rag.pipeline.interfaces.IIntentDetector import IIntentDetector
from com.marmara.rag.model.intent import Intent


class RuleIntentDetector(IIntentDetector):
    """
    Keyword-based intent classifier.
    """

    def __init__(self, keywords: Dict[Intent, Set[str]]):
        self.keywords: Dict[Intent, Set[str]] = keywords

    def detect(self, question: str) -> Intent:
        tokens: List[str] = [t for t in re.split(r"\W+", question.lower()) if t]

        scores: Dict[Intent, int] = {intent: 0 for intent in self.keywords}

        for token in tokens:
            for intent, words in self.keywords.items():
                if token in words:
                    scores[intent] += 1

        best_intent: Intent = Intent.UNKNOWN
        best_score: int = 0

        for intent, score in scores.items():
            if score > best_score:
                best_intent = intent
                best_score = score

        return best_intent
