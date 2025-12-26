import unittest
from unittest.mock import MagicMock, patch, mock_open
import numpy as np
import os

# Test edilecek sınıfın import'u
# (Proje yapına göre yolu ayarlaman gerekebilir)
from com.marmara.rag.data.VectorIndexer import VectorIndexer

class TestVectorIndexer(unittest.TestCase):

    def setUp(self) -> object:

        """Her testten önce çalışacak ortak hazırlıklar."""
        self.mock_index_path: str = "metadata/test_index.index"
        self.mock_chunk_store=MagicMock()
        self.mock_embedder=MagicMock()
        
        # Test edilen sınıfı başlat
        self.indexer=VectorIndexer(
            self.mock_index_path, 
            self.mock_chunk_store, 
            self.mock_embedder
        )

    @patch("com.marmara.rag.pipeline.impl.VectorIndexer.faiss")
    @patch("com.marmara.rag.pipeline.impl.VectorIndexer.os.makedirs")
    @patch("builtins.open", new_callable=mock_open)
    @patch("json.dump")
    def test_index_happy_path(self, mock_json_dump: object, mock_file: object, mock_makedirs: object, mock_faiss: object) -> object:

        """
        Senaryo: Store'da geçerli chunklar var.
        Beklenen: Embedding üretilmesi, FAISS indeksinin oluşturulup kaydedilmesi ve JSON ID haritasının yazılması.
        """
        # 1. Veri Hazırlığı (Mock Data)
        chunk1=MagicMock(text="Merhaba Dünya", doc_id="doc1", chunk_id=0)
        chunk2=MagicMock(text="RAG Sistemi", doc_id="doc2", chunk_id=1)
        self.mock_chunk_store.get_all_chunks.return_value = [chunk1, chunk2]

        # Embedder her çağrıldığında rastgele bir vektör dönsün (Boyut: 384)
        fake_embedding=np.random.rand(384).astype('float32')
        self.mock_embedder.embed.return_value = fake_embedding

        # Faiss index mock'u
        mock_faiss_index=MagicMock()
        mock_faiss.IndexFlatL2.return_value = mock_faiss_index

        # 2. Metodu Çalıştır
        self.indexer.index()

        # 3. Kontroller (Assertions)
        
        # Embedder 2 chunk için 2 kere çağrıldı mı?
        self.assertEqual(self.mock_embedder.embed.call_count, 2)
        
        # FAISS indeksi doğru boyutla oluşturuldu mu? (384)
        mock_faiss.IndexFlatL2.assert_called_with(384)
        
        # Vektörler indekse eklendi mi?
        self.assertTrue(mock_faiss_index.add.called)
        
        # Klasör oluşturma çağrıldı mı?
        mock_makedirs.assert_called_with(os.path.dirname(self.mock_index_path), exist_ok=True)
        
        # Index dosyası diske yazıldı mı?
        mock_faiss.write_index.assert_called_with(mock_faiss_index, self.mock_index_path)
        
        # JSON ID map dosyası açılıp yazıldı mı?
        mock_file.assert_called_with(self.indexer.id_map_path, 'w', encoding='utf-8')
        mock_json_dump.assert_called() # JSON dump çağrıldı mı?

        # JSON'a yazılan verinin içeriğini kontrol et (doc_id_chunk_id formatı)
        args, _ = mock_json_dump.call_args
        saved_ids=args[0] # dump(obj, f) -> ilk argüman obje
        self.assertEqual(saved_ids, ["doc1_0", "doc2_1"])

    def test_index_no_chunks(self) -> object:

        """
        Senaryo: Chunk store boş dönüyor.
        Beklenen: İşlemin erken sonlanması, hiçbir dosya yazma işleminin yapılmaması.
        """
        self.mock_chunk_store.get_all_chunks.return_value = []

        with patch("com.marmara.rag.pipeline.impl.VectorIndexer.faiss") as mock_faiss:
            self.indexer.index()
            
            # Hiçbir şey yapılmamalı
            self.mock_embedder.embed.assert_not_called()
            mock_faiss.write_index.assert_not_called()

    @patch("com.marmara.rag.pipeline.impl.VectorIndexer.faiss")
    def test_index_skips_empty_text(self, mock_faiss: object) -> object:

        """
        Senaryo: Bazı chunkların text alanı boş veya None.
        Beklenen: Boş olanların atlanması, sadece dolu olanların işlenmesi.
        """
        chunk1=MagicMock(text="Dolu", doc_id="1", chunk_id=0)
        chunk2=MagicMock(text="", doc_id="2", chunk_id=0)    # Boş string
        chunk3=MagicMock(text=None, doc_id="3", chunk_id=0)  # None
        
        self.mock_chunk_store.get_all_chunks.return_value = [chunk1, chunk2, chunk3]
        self.mock_embedder.embed.return_value = np.array([0.1, 0.2], dtype='float32')

        self.indexer.index()

        # Sadece 1 tane geçerli chunk var, embedder 1 kere çalışmalı
        self.assertEqual(self.mock_embedder.embed.call_count, 1)
        self.mock_embedder.embed.assert_called_with("Dolu")

if __name__ == '__main__':
    unittest.main()