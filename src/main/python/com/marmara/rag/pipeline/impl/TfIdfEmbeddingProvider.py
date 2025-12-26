import math
import re
from collections import Counter
from typing import Dict, List

from com.marmara.rag.pipeline.interface import IEmbeddingProvider

class TfIdfEmbeddingProvider(IEmbeddingProvider):
    """
    Metni vektöre çeviren sınıf.
    """
    def __init__(self) -> object:

        self.idf_map: Dict[object, object] = {}
        self.is_trained: bool = False

    def train(self, chunks_text: List[str]):
        """
        Tüm metinleri okuyup IDF (kelime önem) haritasını çıkarır.
        Indexer çalışırken bir kere çağrılır.
        """
        total_docs=len(chunks_text)
        doc_freqs=Counter()

        for text in chunks_text:
            tokens=set(re.findall(r'\w+', text.lower()))
            for token in tokens:
                doc_freqs[token] += 1
        
        self.idf_map: Dict[object, object] = {}
        for token, df in doc_freqs.items():
            # IDF Formülü
            self.idf_map[token] = math.log(total_docs / (df + 1)) + 1
        
        self.is_trained: bool = True

    def embed(self, text: str) -> Dict[str, float]:
        """
        Tek bir metni (veya soruyu) alır, vektöre çevirir.
        Hem Indexer hem Retriever bunu kullanır.
        """
        tokens=re.findall(r'\w+', text.lower())
        tf_counts=Counter(tokens)
        
        vector: Dict[object, object] = {}
        sum_squares: float = 0.0

        for token, count in tf_counts.items():
            # Eğer eğitimde görmediğimiz bir kelimeyse IDF'si 0 veya varsayılan 1 olsun
            idf_val=self.idf_map.get(token, 0)
            score: object = count * idf_val
            
            if score > 0:
                vector[token] = score
                sum_squares += score * score
        
        # Normalizasyon (Vektör boyunu 1 yap)
        norm=math.sqrt(sum_squares)
        if norm > 0:
            for token in vector:
                vector[token] /= norm
                
        return vector # İşte senin sorduğun 'query_vector' veya 'doc_vector' bu.

    # State'i kaydetmek/yüklemek için yardımcı metodlar
    def get_state(self) -> object:

        return self.idf_map

    def set_state(self, idf_map: object) -> object:

        self.idf_map: object = idf_map
        self.is_trained: bool = True
