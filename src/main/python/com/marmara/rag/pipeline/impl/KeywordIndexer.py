# src/main/python/com/marmara/rag/pipeline/impl/KeywordIndexer.py

from typing import List

from com.marmara.rag.data import IndexEntry, JsonChunkStore, KeywordIndex
from com.marmara.rag.pipeline.interfaces.IIndexer import IIndexer
from com.marmara.rag.stage import RagContext


class KeywordIndexer(IIndexer):
    def __init__(self, index: KeywordIndex, chunk_store: JsonChunkStore):
        self.keyword_index: KeywordIndex = index
        self.chunk_store: JsonChunkStore = chunk_store

    def index(self, context: RagContext) -> None:
        query_terms: List[str] = getattr(context, "query_terms", [])
        if not query_terms:
            return

        for term in query_terms:
            if not self.keyword_index.get_entries(term):
                self._scan_and_index_term(term)

    def _scan_and_index_term(self, term: str) -> None:
        search_term = term.lower()

        for chunk in self.chunk_store.get_all_chunks():
            text = chunk.text.lower()
            count = self._count_occurrences(text, search_term)

            if count > 0:
                entry = IndexEntry(chunk.doc_id, chunk.chunk_id, count)
                self.keyword_index.add_entry(term, entry)

    def _count_occurrences(self, text: str, term: str) -> int:
        return text.count(term)
