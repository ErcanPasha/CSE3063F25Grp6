# src/rag/pipeline/interfaces/IIntentDetector.py

from abc import ABC, abstractmethod
from com.marmara.rag.model.intent import Intent


class IIntentDetector(ABC):
    """
    Interface for intent detection modules.
    """

    @abstractmethod
    def detect(self, question: str) -> Intent:
        """
        Determine the user's intent based on the question text.
        """
        pass
