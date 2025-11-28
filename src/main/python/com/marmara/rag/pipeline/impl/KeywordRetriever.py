# src/rag/pipeline/impl/keyword_retriever.py

from typing import List, Dict
from rag.model.hit import Hit
from rag.pipeline.interfaces.IRetriever import IRetriever
from rag.data.data import KeywordIndex, JsonChunkStore
from rag.stage.rag_context import RagContext


class KeywordRetriever(IRetriever):
    """
    Keyword-based retrieval module.
    """

    def __init__(self, index: KeywordIndex, chunk_store: JsonChunkStore, top_k: int):
        self.index: KeywordIndex = index
        self.chunk_store: JsonChunkStore = chunk_store
        self.top_k: int = top_k

    def retrieve(self, context: RagContext) -> None:
        query_terms: List[str] = context.query_terms

        if not query_terms:
            print("warning: No query terms. Retrieval skipped.")
            return

        # 1. Scoring (term frequency based)
        score_map: Dict[str, float] = {}
        for term in query_terms:
            entries = self.index.get_entries(term)
            for entry in entries:
                key = f"{entry.doc_id}_{entry.chunk_id}"
                score_map[key] = score_map.get(key, 0.0) + entry.count

        # 2. Convert score map → Hit list
        hits: List[Hit] = []
        for key, score in score_map.items():
            doc_id, chunk_id_str = key.rsplit("_", 1)
            try:
                chunk_id = int(chunk_id_str)
                chunk = self.chunk_store.get_chunk(doc_id, chunk_id)
                if chunk:
                    hits.append(Hit(chunk, score))
            except ValueError:
                continue

        # 3. Sort hits
        hits.sort(key=lambda h: (-h.score, h.chunk.doc_id, h.chunk.chunk_id))

        # 4. Top-k filtering
        context.retrieved_hits = hits[: self.top_k]

        print(f"Retrieval completed. Total hits: {len(hits)}")
