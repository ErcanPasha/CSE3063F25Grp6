# src/main/python/com/marmara/rag/pipeline/impl/VectorIndexer.py

from com.marmara.rag.pipeline.interfaces.IIndexer import IIndexer
from com.marmara.rag.data import UnifiedIndex, JsonChunkStore

class VectorIndexer(IIndexer):
    def __init__(self, unified_index: UnifiedIndex, chunk_store: JsonChunkStore, embedder):
        self.unified_index = unified_index
        self.chunk_store = chunk_store
        self.embedder = embedder

    def index(self, context): 
        # 1. Mevcut veriyi yükle
        self.unified_index.load()
        chunks = self.chunk_store.get_all_chunks()
        
        if not chunks: return

        # 2. EĞİTİM (Senin versiyonundaki kritik adım)
        # Eğer embedder istatistiksel ise (TF-IDF gibi) tüm metni görmeli
        all_texts = [c.text for c in chunks if c.text]
        if hasattr(self.embedder, 'train'):
            self.embedder.train(all_texts)
            if hasattr(self.embedder, 'get_state'):
                self.unified_index.set_idf_map(self.embedder.get_state())

        # 3. LAZY INDEXING (Sadece yeni olanları ekle)
        new_vectors_added = False
        for chunk in chunks:
            if not chunk.text: continue
            
            unique_id = f"{chunk.doc_id}_{chunk.chunk_id}"
            
            # Eğer zaten varsa tekrar embed etme (Performans farkı burada)
            if hasattr(self.unified_index, 'has_vector') and self.unified_index.has_vector(unique_id):
                continue
            
            vector = self.embedder.embed(chunk.text)
            self.unified_index.add_vector(unique_id, vector)
            new_vectors_added = True

        # 4. Sadece değişiklik varsa kaydet
        if new_vectors_added:
            self.unified_index.save()
            print("İndeksleme tamamlandı ve yeni vektörler kaydedildi.")