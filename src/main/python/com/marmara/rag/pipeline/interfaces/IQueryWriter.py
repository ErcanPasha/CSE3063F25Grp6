# src/rag/pipeline/interfaces/IQueryWriter.py

from abc import ABC, abstractmethod
from typing import List
from com.marmara.rag.model.intent import Intent


class IQueryWriter(ABC):
    """
    Interface for query-writing components.
    """

    @abstractmethod
    def write(self, question: str, intent: Intent) -> List[str]:
        """
        Converts the user's question + detected intent into query tokens.
        """
        pass
