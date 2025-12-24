from typing import List
from com.marmara.rag.pipeline.impl import TfIdfEmbeddingProvider
from com.marmara.rag.data import UnifiedIndex
from com.marmara.rag.data import JsonChunkStore
from com.marmara.rag.pipeline.interface import IRetriever
from com.marmara.rag.model import Hit
from com.marmara.rag.stage import RagContext




class VectorRetriever(IRetriever):
    def __init__(self, unified_index: UnifiedIndex, chunk_store: JsonChunkStore, embedder: TfIdfEmbeddingProvider, top_k=5):
        self.unified_index = unified_index
        self.chunk_store = chunk_store
        self.embedder = embedder
        self.top_k = top_k

    def retrieve(self, context: RagContext) -> List[Hit]:
        self.unified_index.load()
        
        # 1. Embedder durumunu güncelle
        saved_idf = self.unified_index.get_idf_map()
        self.embedder.set_state(saved_idf)
        
        # 2. KRİTİK BAĞLANTI: QueryWriter'ın hazırladığı terimleri al
        # HeuristicQueryWriter'ın temizlediği ve booster eklediği kelimeleri kullanıyoruz.
        query_terms = context.get_query_terms()
        
        if not query_terms:
            # Fallback: Eğer liste boşsa ham soruyu kullan
            query_text = context.get_question()
        else:
            # Temizlenmiş ve zenginleştirilmiş terimleri birleştir
            query_text = " ".join(query_terms)
            
        # Zenginleştirilmiş metni vektöre çevir (Daha yüksek doğruluk sağlar)
        query_vector = self.embedder.embed(query_text) 

        # 3. Benzerlik Hesaplama (Dot Product)
        doc_vectors = self.unified_index.vectors
        scores = []

        for doc_id, doc_vector in doc_vectors.items():
            dot_product = 0.0
            for token, q_val in query_vector.items():
                if token in doc_vector:
                    dot_product += q_val * doc_vector[token]
            
            if dot_product > 0:
                scores.append((doc_id, dot_product))

        # 4. Sıralama ve Sonuçları Context'e Yazma
        scores.sort(key=lambda x: x[1], reverse=True)
        
        hits = []
        for doc_id, score in scores[:self.top_k]:
            chunk = self.chunk_store.get_chunk_by_id(doc_id)
            if chunk:
                hits.append(Hit(chunk, score))

        context.set_retrieved_hits(hits)
        return hits