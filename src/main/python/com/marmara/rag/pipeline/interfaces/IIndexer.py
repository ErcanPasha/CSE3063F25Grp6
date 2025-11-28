# src/rag/pipeline/interfaces/IIndexer.py

from abc import ABC, abstractmethod
from rag.stage.rag_context import RagContext


class IIndexer(ABC):
    """
    Interface for index-building strategies.
    """

    @abstractmethod
    def index(self, context: RagContext) -> None:
        """
        Updates or builds index structures using data inside the context.
        """
        pass
