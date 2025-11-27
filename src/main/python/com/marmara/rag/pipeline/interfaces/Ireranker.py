from abc import ABC, abstractmethod

class IReranker(ABC):
    @abstractmethod
    def rerank(self, context):
        pass
