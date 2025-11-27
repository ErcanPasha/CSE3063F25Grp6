from com.marmara.rag.data import IndexEntry
from com.marmara.rag.pipeline.interface import IIndexer

class KeywordIndexer(IIndexer):
    def __init__(self, index, chunk_store):
        # DÜZELTME: self.index ismi metod ismiyle çakıştığı için self.keyword_index yapıldı
        self.keyword_index = index
        self.chunk_store = chunk_store

    def index(self, context):
        query_terms = getattr(context, 'query_terms', [])
        if not query_terms:
            return

        for term in query_terms:
            if not self.keyword_index.get_entries(term):
                self._scan_and_index_term(term)

    def _scan_and_index_term(self, term):
        search_term = term.lower()

        for chunk in self.chunk_store.get_all_chunks():
            text = chunk.text.lower()
            count = self._count_occurrences(text, search_term)

            if count > 0:
                entry = IndexEntry(chunk.doc_id, chunk.chunk_id, count)
                # self.index -> self.keyword_index olarak değişti
                self.keyword_index.add_entry(term, entry)

    def _count_occurrences(self, text, term):
        return text.count(term)