from abc import ABC, abstractmethod
from typing import List, Any
class IReranker(ABC):
    """
    Java: public interface IReranker
    """

    @abstractmethod
    def rerank(self, context) -> None:
        """
        Retriever'dan gelen sonuçları yeniden sıralar.
        
        :param context: Pipeline bağlamı (RagContext)
        """
        pass