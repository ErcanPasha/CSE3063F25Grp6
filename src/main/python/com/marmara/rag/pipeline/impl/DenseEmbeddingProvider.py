from sentence_transformers import SentenceTransformer
import numpy as np
from typing import List, Any
from com.marmara.rag.pipeline.interface import IEmbeddingProvider

class DenseEmbeddingProvider(IEmbeddingProvider):
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2') -> object:

        # Hafif ve hızlı bir model olan MiniLM kullanıyoruz
        self.model=SentenceTransformer(model_name)

    def embed(self, text: str) -> np.ndarray:
        """Metni yoğun (dense) bir numpy vektörüne çevirir."""
        return self.model.encode(text).astype('float32')

    def train(self, corpus: List[str]) -> None:
        """Pre-trained modellerde yerel eğitime (IDF hesaplamaya) gerek yoktur."""
        pass

    def get_state(self) -> Any:
        return None

    def set_state(self, state: Any) -> None:
        pass