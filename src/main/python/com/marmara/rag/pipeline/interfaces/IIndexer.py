import os
from abc import ABC, abstractmethod

# Varsayılan importlar (Projenizdeki diğer modüllerden gelmeli)
# from com.marmara.rag.core import RagContext
# from com.marmara.rag.data import IndexEntry, JsonChunkStore, KeywordIndex
# from com.marmara.rag.model import Chunk

class IIndexer(ABC):
    """
    İndeksleme stratejileri için ortak arayüz.
    Verilen context içindeki sorgu terimlerini veya gerekli verileri kullanarak indeksi günceller.
    """
    @abstractmethod
    def index(self, context):
        pass