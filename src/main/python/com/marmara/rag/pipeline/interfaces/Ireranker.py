# src/rag/pipeline/interfaces/IReranker.py

from abc import ABC, abstractmethod
from com.marmara.rag.stage import RagContext


class IReranker(ABC):
    """
    Interface for reranking retrieval results.
    """

    @abstractmethod
    def rerank(self, context: RagContext) -> None:
        pass
