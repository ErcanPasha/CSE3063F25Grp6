from typing import List, Optional
import faiss
import numpy as np
import json
import os
from com.marmara.rag.pipeline.interface import IRetriever
from com.marmara.rag.model.hit import Hit
from com.marmara.rag.stage import RagContext

class VectorRetriever(IRetriever):
    def __init__(self, index_path: object, chunk_store: object, embedder: object, top_k: object = 5) -> object:

        self.index_path: object = index_path
        self.chunk_store: object = chunk_store
        self.embedder: object = embedder
        self.top_k: object = top_k
        self.id_map_path=index_path.replace(".index", "_ids.json")
        self.index: Optional[object] = None
        self.id_map: Optional[object] = None

    def _load_index(self) -> object:

        if self.index is None and os.path.exists(self.index_path) and os.path.getsize(self.index_path) > 0:
            try:
                self.index=faiss.read_index(self.index_path)
                with open(self.id_map_path, 'r', encoding='utf-8') as f:
                    self.id_map=json.load(f)
            except Exception as e:
                print(f"[Retriever] İndeks okuma hatası: {e}. Lütfen indeksi yeniden oluşturun.")

    def retrieve(self, context: RagContext) -> list:
        self._load_index()
        if not self.index:
            print("[Retriever] Hata: İndeks dosyası bulunamadı.")
            return []

        # Sorguyu birleştir ve vektöre çevir
        query_text=" ".join(context.get_query_terms()) if context.get_query_terms() else context.get_question()
        query_emb=self.embedder.embed(query_text).reshape(1, -1).astype('float32')
        
        # Faiss ile en yakın komşuları ara
        distances, indices = self.index.search(query_emb, self.top_k)
        
        hits: List[object] = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx == -1: continue # Eşleşme yoksa atla
            
            unique_id: object = self.id_map[idx]
            doc_id, chunk_id = unique_id.rsplit("_", 1)
            chunk=self.chunk_store.get_chunk(doc_id, int(chunk_id))
            
            if chunk:
                # L2 mesafesini skora çevir (daha küçük mesafe = daha yüksek benzerlik)
                score=1.0 / (1.0 + dist)
                hits.append(Hit(chunk, score))
        
        context.set_retrieved_hits(hits)
        return hits
    
