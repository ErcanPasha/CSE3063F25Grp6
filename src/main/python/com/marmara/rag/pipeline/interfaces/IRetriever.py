# src/rag/pipeline/interfaces/IRetriever.py

from abc import ABC, abstractmethod
from typing import List
from rag.stage.rag_context import RagContext
from rag.model.hit import Hit


class IRetriever(ABC):
    """
    Interface for retrieval components.
    """

    @abstractmethod
    def retrieve(self, context: RagContext) -> List[Hit]:
        """
        Retrieve candidate chunks based on query terms inside the context.
        """
        pass
