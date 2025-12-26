# src/main/python/com/marmara/rag/stage/RagContext.py

from typing import List, Optional
from com.marmara.rag.model.hit import Hit
from com.marmara.rag.model.answer import Answer

class RagContext:
    """
    Holds all shared state during pipeline execution.
    Modified: intent field is now a List[str] representing tags.
    """

    def __init__(self, question: str) -> object:

        # Initial user input
        self.question: str = question

        # Fields populated during the pipeline
        self.intent_tags: List[str] = [] # DEĞİŞTİ: Enum yerine string listesi
        self.query_terms: List[str] = []
        self.retrieved_hits: List[Hit] = []
        self.ranked_hits: List[Hit] = []
        self.answer: Optional[Answer] = None

    # ---------- GETTER / SETTER ----------

    def get_question(self) -> str:
        return self.question

    def set_intent_tags(self, tags: List[str]) -> None:
        self.intent_tags: object = tags

    def get_intent_tags(self) -> List[str]:
        return self.intent_tags

    def set_query_terms(self, terms: List[str]) -> None:
        self.query_terms: object = terms

    def get_query_terms(self) -> List[str]:
        return self.query_terms

    def set_retrieved_hits(self, hits: List[Hit]) -> None:
        self.retrieved_hits: object = hits

    def get_retrieved_hits(self) -> List[Hit]:
        return self.retrieved_hits

    def set_ranked_hits(self, hits: List[Hit]) -> None:
        self.ranked_hits: object = hits

    def get_ranked_hits(self) -> List[Hit]:
        return self.ranked_hits

    def set_answer(self, answer: Answer) -> None:
        self.answer: object = answer

    def get_answer(self) -> Optional[str]:
        return self.answer.text if self.answer else None