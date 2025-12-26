# src/main/python/com/marmara/rag/pipeline/interface/IIndexer.py
from abc import ABC, abstractmethod

class IIndexer(ABC):
    """
    Offline indeksleme stratejileri için temel arayüz.
    """
    @abstractmethod
    def index(self) -> None:
        """
        İndeksleme işlemini başlatır.
        """
        pass