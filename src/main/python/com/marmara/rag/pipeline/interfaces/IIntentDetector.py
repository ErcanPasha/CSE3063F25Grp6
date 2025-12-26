# src/rag/pipeline/interfaces/IIntentDetector.py

from abc import ABC, abstractmethod
from typing import List

class IIntentDetector(ABC):
    """
    Interface for intent detection modules.
    """

    @abstractmethod
    def detect(self, question: str) -> List[str]:
        """
        Determine the user's intent tags based on the question text.
        Returns a list of 2 tags.
        """
        pass