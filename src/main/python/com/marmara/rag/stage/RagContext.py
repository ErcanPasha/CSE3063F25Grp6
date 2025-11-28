# src/rag/stage/rag_context.py

from typing import List, Optional

from com.marmara.rag.model.intent import Intent
from com.marmara.rag.model.hit import Hit
from com.marmara.rag.model.answer import Answer


class RagContext:
    """
    Holds all shared state during pipeline execution.
    """

    def __init__(self, question: str):
        # Initial user input
        self.question: str = question

        # Fields populated during the pipeline
        self.intent: Optional[Intent] = None
        self.query_terms: List[str] = []
        self.retrieved_hits: List[Hit] = []
        self.ranked_hits: List[Hit] = []
        self.answer: Optional[Answer] = None

    # ---------- GETTER / SETTER (Java uyumlu) ----------

    def get_question(self) -> str:
        return self.question

    def set_intent(self, intent: Intent) -> None:
        self.intent = intent

    def get_intent(self) -> Optional[Intent]:
        return self.intent

    def set_query_terms(self, terms: List[str]) -> None:
        self.query_terms = terms

    def get_query_terms(self) -> List[str]:
        return self.query_terms

    def get_answer(self) -> Optional[str]:
        return self.answer.text if self.answer else None
