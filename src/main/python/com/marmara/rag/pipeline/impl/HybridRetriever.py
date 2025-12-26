import faiss
import numpy as np
import json
import os
from typing import List, Set, Optional

from com.marmara.rag.pipeline.interfaces.IRetriever import IRetriever
from com.marmara.rag.model.hit import Hit
from com.marmara.rag.stage import RagContext
from com.marmara.rag.data import JsonChunkStore
from com.marmara.rag.pipeline.interface import IEmbeddingProvider

class HybridRetriever(IRetriever):
    """
    Hem Vektör benzerliğini hem de Intent Tag eşleşmesini kullanan gelişmiş Retriever.
    Formül: Final Score = Vector Score + (Match Count * Tag Weight)
    """
    def __init__(self, index_path: str, chunk_store: JsonChunkStore, embedder: IEmbeddingProvider, top_k: int = 5, tag_weight: float = 2.0) -> object:

        self.index_path: object = index_path
        self.chunk_store: object = chunk_store
        self.embedder: object = embedder
        self.top_k: object = top_k
        self.tag_weight: object = tag_weight # Tag eşleşmesi başına verilecek ekstra puan
        
        self.id_map_path: object = index_path.replace(".index", "_ids.json")
        self.index: Optional[object] = None
        self.id_map: Optional[object] = None

    def _load_index(self) -> object:

        if self.index is None and os.path.exists(self.index_path):
            try:
                self.index: object = faiss.read_index(self.index_path)
                with open(self.id_map_path, 'r', encoding='utf-8') as f:
                    self.id_map: object = json.load(f)
            except Exception as e:
                print(f"[HybridRetriever] İndeks okuma hatası: {e}")

    def retrieve(self, context: RagContext) -> List[Hit]:
        self._load_index()
        if not self.index:
            print("[HybridRetriever] Hata: İndeks dosyası yok.")
            return []

        # 1. Sorgu Vektörünü Hazırla
        query_text: object = " ".join(context.get_query_terms()) if context.get_query_terms() else context.get_question()
        query_emb: object = self.embedder.embed(query_text).reshape(1, -1).astype('float32')
        
        # 2. Intent Tag'lerini Al (IntentDetector'dan gelenler)
        # Liste içinde string olarak geliyorlar: ["Course_Content", "Syllabus"]
        query_tags_set: object = set(context.get_intent_tags())
        
        # 3. Vektör Araması (Daha geniş bir havuz çekiyoruz, örneğin top_k * 5)
        # Çünkü tag eşleşmesi olan ama vektör skoru biraz düşük olanları kaçırmak istemeyiz.
        pool_size: object = self.top_k * 10 
        distances, indices = self.index.search(query_emb, pool_size)
        
        hits: List[object] = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx == -1: continue
            
            unique_id: object = self.id_map[idx]
            doc_id, chunk_id_str = unique_id.rsplit("_", 1)
            chunk: object = self.chunk_store.get_chunk(doc_id, int(chunk_id_str))
            
            if chunk:
                # Vektör Skoru (0 ile 1 arası normalize etmeye çalışıyoruz)
                # L2 Distance (küçük iyi) -> Similarity (büyük iyi)
                vector_score: object = 1.0 / (1.0 + dist)
                
                # 4. Tag Eşleşme Puanı Hesapla (BOOSTING)
                match_count: int = 0
                if chunk.intent_tags:
                    chunk_tags_set: object = set(chunk.intent_tags)
                    # Kesişim kümesi (ortak elemanlar)
                    matches: object = query_tags_set.intersection(chunk_tags_set)
                    match_count: object = len(matches)
                
                # Tag puanı: Her eşleşme için weight kadar ekle
                tag_score: object = match_count * self.tag_weight
                
                # Toplam Skor
                final_score: object = vector_score + tag_score
                
                if match_count > 0:
                    # Debug için yazdıralım
                    print(f"   [Boost] Chunk: {unique_id} | Ortak Tagler: {match_count} | Ek Puan: {tag_score}")

                hits.append(Hit(chunk, final_score))
        
        # 5. Puana Göre Sırala ve Kes
        hits.sort(key=lambda h: h.score, reverse=True)
        final_hits: object = hits[:self.top_k]
        
        context.set_retrieved_hits(final_hits)
        return final_hits