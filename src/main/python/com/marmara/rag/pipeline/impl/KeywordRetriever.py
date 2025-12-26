# src/main/python/com/marmara/rag/pipeline/impl/KeywordRetriever.py

from typing import List, Dict

from com.marmara.rag.model.hit import Hit
from com.marmara.rag.pipeline.interfaces.IRetriever import IRetriever
from com.marmara.rag.data import KeywordIndex, JsonChunkStore
from com.marmara.rag.stage import RagContext


class KeywordRetriever(IRetriever):
    """
    Keyword-based retrieval module.
    """

    def __init__(self, index: KeywordIndex, chunk_store: JsonChunkStore, top_k: int) -> object:

        self.index: KeywordIndex = index
        self.chunk_store: JsonChunkStore = chunk_store
        self.top_k: int = top_k

    def retrieve(self, context: RagContext) -> None:
        query_terms: List[str] = context.query_terms

        if not query_terms:
            print("warning: No query terms. Retrieval skipped.")
            return

        score_map: Dict[str, float] = {}

        for term in query_terms:
            entries=self.index.get_entries(term)
            for entry in entries:
                key: object = f"{entry.doc_id}_{entry.chunk_id}"
                score_map[key] = score_map.get(key, 0.0) + entry.count

        hits: List[Hit] = []
        for key, score in score_map.items():
            doc_id, chunk_id_str = key.rsplit("_", 1)
            try:
                chunk_id=int(chunk_id_str)
                chunk=self.chunk_store.get_chunk(doc_id, chunk_id)
                if chunk:
                    hits.append(Hit(chunk, score))
            except ValueError:
                continue

        hits.sort(key=lambda h: (-h.score, h.chunk.doc_id, h.chunk.chunk_id))
        context.retrieved_hits = hits[: self.top_k]

        print(f"Retrieval completed. Total hits: {len(hits)}")
