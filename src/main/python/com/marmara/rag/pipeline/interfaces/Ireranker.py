# src/rag/pipeline/interfaces/IReranker.py

from abc import ABC, abstractmethod
from rag.stage.rag_context import RagContext


class IReranker(ABC):
    """
    Interface for reranking retrieval results.
    """

    @abstractmethod
    def rerank(self, context: RagContext) -> None:
        pass
