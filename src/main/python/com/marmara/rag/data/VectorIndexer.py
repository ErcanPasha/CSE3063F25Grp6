# src/main/python/com/marmara/rag/pipeline/impl/VectorIndexer.py
import faiss
import numpy as np
import os
import json
from com.marmara.rag.data import IIndexer

class VectorIndexer(IIndexer):
    def __init__(self, index_path, chunk_store, embedder):
        self.index_path = index_path
        self.chunk_store = chunk_store
        self.embedder = embedder
        self.id_map_path = index_path.replace(".index", "_ids.json")

    def index(self) -> None:
        chunks = self.chunk_store.get_all_chunks()
        if not chunks: 
            print("[VectorIndexer] İndekslenecek chunk bulunamadı.")
            return

        embeddings = []
        doc_ids = []

        print(f"[VectorIndexer] {len(chunks)} parça vektörleştiriliyor...")
        for chunk in chunks:
            if not chunk.text: continue
            emb = self.embedder.embed(chunk.text)
            embeddings.append(emb)
            doc_ids.append(f"{chunk.doc_id}_{chunk.chunk_id}")

        embeddings = np.array(embeddings).astype('float32')
        dimension = embeddings.shape[1]
        
        index = faiss.IndexFlatL2(dimension)
        index.add(embeddings)
        
        os.makedirs(os.path.dirname(self.index_path), exist_ok=True)
        faiss.write_index(index, self.index_path)
        with open(self.id_map_path, 'w', encoding='utf-8') as f:
            json.dump(doc_ids, f)
        
        print(f"[VectorIndexer] Faiss indeksi kaydedildi: {self.index_path}")