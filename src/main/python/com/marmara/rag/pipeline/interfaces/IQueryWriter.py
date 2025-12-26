# src/rag/pipeline/interfaces/IQueryWriter.py

from abc import ABC, abstractmethod
from typing import List

class IQueryWriter(ABC):
    """
    Interface for query-writing components.
    """

    @abstractmethod
    def write(self, question: str) -> List[str]:
        """
        Converts the user's question into searchable query tokens.
        No intent dependency.
        """
        pass