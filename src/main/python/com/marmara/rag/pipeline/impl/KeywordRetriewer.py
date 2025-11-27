from typing import List, Dict
from rag.model.hit import Hit
# Arayüzü import ediyoruz
from rag.pipeline.interface import IRetriever 

class KeywordRetriever(IRetriever):  # <--- BAK BURASI DEĞİŞTİ (implements IRetriever)
    """
    Keyword tabanlı arama motoru.
    IRetriever arayüzünü implemente eder.
    """

    def __init__(self, index, chunk_store, top_k: int):
        self.index = index
        self.chunk_store = chunk_store
        self.top_k = top_k

    # @override (Python'da zorunlu değil ama iyi bir alışkanlık)
    def retrieve(self, context) -> None:
        query_terms = context.query_terms
        
        if not query_terms:
            print("warning: No query term, retrieval skipped.")
            return

        # ... (Kodun geri kalanı aynı) ...
        
        # 1. SKORLAMA
        score_map: Dict[str, float] = {}
        for term in query_terms:
            entries = self.index.get_entries(term)
            for entry in entries:
                key = f"{entry.doc_id}_{entry.chunk_id}"
                current_score = score_map.get(key, 0.0)
                score_map[key] = current_score + entry.count

        # 2. HIT DÖNÜŞÜMÜ
        all_hits: List[Hit] = []
        for key, score in score_map.items():
            last_underscore = key.rfind("_")
            if last_underscore == -1: continue

            doc_id = key[:last_underscore]
            chunk_id_str = key[last_underscore + 1:]

            try:
                chunk_id = int(chunk_id_str)
                chunk = self.chunk_store.get_chunk(doc_id, chunk_id)
                if chunk:
                    all_hits.append(Hit(chunk, score))
            except ValueError:
                pass

        # 3. SIRALAMA
        all_hits.sort(key=lambda h: (-h.score, h.chunk.doc_id, h.chunk.chunk_id))

        # 4. FİLTRELEME
        limit = min(len(all_hits), self.top_k)
        context.retrieved_hits = all_hits[:limit]

        print(f"Retrieval completed. Total hits: {len(all_hits)}")