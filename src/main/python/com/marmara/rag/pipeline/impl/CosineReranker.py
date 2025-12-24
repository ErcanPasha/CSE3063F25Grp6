import math
import re
from typing import List, Dict, Any

from com.marmara.rag.pipeline.interfaces import IReranker
from com.marmara.rag.stage.Pipeline import RagContext
from com.marmara.rag.model.hit import Hit

class CosineReranker(IReranker):
    """
    Iteration 2 gereksinimi olan 'Alternate Reranker'.
    RagContext yapısına uyumlu hale getirilmiştir.
    """

    def __init__(self):
        pass

    def rerank(self, context: RagContext) -> None:
        """
        Context içindeki 'retrieved_hits' listesini alır,
        Cosine Similarity'e göre puanlar ve
        'ranked_hits' olarak context'e geri yazar.
        """
        # 1. Verileri Context'ten çek
        hits = context.get_retrieved_hits()
        query = context.get_question()

        if not hits:
            context.set_ranked_hits([])
            return

        # 2. Sorguyu vektöre çevir
        query_vec = self._text_to_vector(query)

        for hit in hits:
            # Hit içindeki Chunk metnini al
            # Önceki hit.py düzenlememize göre hit.chunk bir nesnedir.
            # Chunk nesnesinin 'text' alanına erişiyoruz.
            try:
                doc_text = hit.chunk.text
            except AttributeError:
                # Eğer chunk yapısı farklıysa veya text yoksa güvenlik önlemi
                doc_text = str(hit.chunk)
            
            # 3. Dokümanı vektöre çevir
            doc_vec = self._text_to_vector(doc_text)
            
            # 4. Benzerliği hesapla
            similarity = self._compute_cosine_similarity(query_vec, doc_vec)
            
            # 5. Yeni skoru ata
            hit.score = similarity

        # 6. Sıralama (Skor yüksekten düşüğe)
        # Not: Eşitlik durumunda (tie-break) id sıralaması eklenebilir.
        # Python'da negatif skor vererek (-x.score) DESC, diğerlerinde ASC yapabiliriz.
        # Ancak basitçe reverse=True kullanıyoruz.
        hits.sort(key=lambda x: x.score, reverse=True)

        # 7. Sonucu Context'e geri yaz (Burası kritik, pipeline buradan devam edecek)
        context.set_ranked_hits(hits)

    def _text_to_vector(self, text: str) -> Dict[str, int]:
        """
        Metni temizler, tokenlere ayırır ve frekans sözlüğü oluşturur.
        """
        if not text:
            return {}
            
        text = text.lower()
        tokens = re.findall(r'\w+', text)
        
        vec = {}
        for token in tokens:
            vec[token] = vec.get(token, 0) + 1
        return vec

    def _compute_cosine_similarity(self, vec1: Dict[str, int], vec2: Dict[str, int]) -> float:
        """
        İki frekans sözlüğü arasındaki Cosine Similarity'i hesaplar.
        """
        intersection = set(vec1.keys()) & set(vec2.keys())
        
        dot_product = sum(vec1[x] * vec2[x] for x in intersection)
        
        norm1 = math.sqrt(sum(val**2 for val in vec1.values()))
        norm2 = math.sqrt(sum(val**2 for val in vec2.values()))
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
            
        return dot_product / (norm1 * norm2)