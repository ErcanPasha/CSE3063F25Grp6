# src/main/python/com/marmara/rag/pipeline/impl/KeywordIndexer.py
from com.marmara.rag.data import IndexEntry, JsonChunkStore, KeywordIndex
from com.marmara.rag.data import IIndexer

class KeywordIndexer(IIndexer):
    def __init__(self, keyword_index: KeywordIndex, chunk_store: JsonChunkStore) -> object:

        self.keyword_index: object = keyword_index
        self.chunk_store: object = chunk_store

    def index(self) -> None:
        """
        Tüm chunk store'u tarar ve kelime bazlı ters dizin (inverted index) oluşturur.
        """
        print("[KeywordIndexer] Anahtar kelime indeksi oluşturuluyor...")
        all_chunks=self.chunk_store.get_all_chunks()

        for chunk in all_chunks:
            # Basit bir kelime ayırma (tokenization)
            words=set(chunk.text.lower().split()) 
            
            for word in words:
                count=chunk.text.lower().count(word)
                if count > 0:
                    entry=IndexEntry(chunk.doc_id, chunk.chunk_id, count)
                    self.keyword_index.add_entry(word, entry)
        
        # KeywordIndex nesnesinin kendini diske kaydetme metodu olduğunu varsayıyorum
        self.keyword_index.save() 
        print(f"[KeywordIndexer] {len(all_chunks)} chunk başarıyla tarandı.")