from typing import List
import unittest
from unittest.mock import MagicMock, patch, mock_open
import numpy as np
import json

from com.marmara.rag.pipeline.impl.VectorRetriever import VectorRetriever
from com.marmara.rag.stage import RagContext

class TestVectorRetriever(unittest.TestCase):

    def setUp(self) -> object:

        self.index_path: str = "metadata/test.index"
        self.top_k: int = 2
        
        self.mock_chunk_store=MagicMock()
        self.mock_embedder=MagicMock()

    @patch("com.marmara.rag.pipeline.impl.VectorRetriever.faiss") # Faiss kütüphanesini mockla
    @patch("builtins.open", new_callable=mock_open, read_data='["doc1_0", "doc2_1"]') # JSON dosyasını mockla
    @patch("json.load") # json.load'u mockla
    def test_retrieve_happy_path(self, mock_json_load: object, mock_file: object, mock_faiss: object) -> object:

        """
        Senaryo: Index yüklenir, sorgu atılır ve Faiss sonuç döner.
        Beklenen: Context içine Chunk nesnelerinin dolması.
        """
        # --- 1. Hazırlık (Initialization Mocking) ---
        # json.load çağrıldığında ID listesini dönsün
        id_list: List[object] = ["doc1_0", "doc2_1", "doc3_2"]
        mock_json_load.return_value = id_list
        
        # Faiss index mock'u
        mock_index_instance=MagicMock()
        mock_faiss.read_index.return_value = mock_index_instance
        
        # Retriever'ı başlat (__init__ içindeki dosya okumalar mocklandı)
        retriever=VectorRetriever(self.index_path, self.mock_chunk_store, self.mock_embedder, self.top_k)

        # --- 2. Retrieve Süreci Hazırlığı ---
        context=RagContext("test query")
        
        # A. Embedder bir vektör dönsün
        fake_query_vec=np.array([0.1, 0.2], dtype='float32')
        self.mock_embedder.embed.return_value = fake_query_vec
        
        # B. Faiss search sonucu (Distances, Indices)
        # Indices: 0. ve 1. sıradaki elemanları bulsun ("doc1_0", "doc2_1")
        # Faiss numpy array döner: shape (1, k)
        mock_indices=np.array([[0, 1]], dtype='int64') 
        mock_distances=np.array([[0.5, 0.4]], dtype='float32')
        mock_index_instance.search.return_value = (mock_distances, mock_indices)

        # C. ChunkStore'dan chunkların dönmesi
        chunk1=MagicMock(doc_id="doc1", chunk_id=0, text="Chunk 1")
        chunk2=MagicMock(doc_id="doc2", chunk_id=1, text="Chunk 2")
        
        # get_chunk metodunun sırayla ne döneceğini ayarla
        # Kodun chunk_store.get_chunk(doc_id, chunk_id) çağırdığını varsayıyoruz
        def get_chunk_side_effect(doc_id: object, chunk_id: object) -> object:

            if doc_id == "doc1" and chunk_id == 0: return chunk1
            if doc_id == "doc2" and chunk_id == 1: return chunk2
            return None
        self.mock_chunk_store.get_chunk.side_effect = get_chunk_side_effect

        # --- 3. Çalıştır ---
        retriever.process(context)

        # --- 4. Kontroller ---
        # Embedder çağrıldı mı?
        self.mock_embedder.embed.assert_called_with("test query")
        
        # Faiss search doğru vektör ve k ile çağrıldı mı?
        # (Numpy array karşılaştırması biraz tricklidir, basitleştirilmiş kontrol)
        mock_index_instance.search.assert_called()
        args, _ = mock_index_instance.search.call_args
        self.assertEqual(args[1], self.top_k) # k parametresi doğru mu?

        # Sonuçlar context'e eklendi mi?
        self.assertEqual(len(context.retrieved_docs), 2)
        self.assertEqual(context.retrieved_docs[0].doc_id, "doc1")
        self.assertEqual(context.retrieved_docs[1].doc_id, "doc2")

    @patch("com.marmara.rag.pipeline.impl.VectorRetriever.faiss")
    @patch("builtins.open", new_callable=mock_open, read_data='[]')
    @patch("json.load")
    def test_retrieve_ignores_invalid_indices(self, mock_json: object, mock_file: object, mock_faiss: object) -> object:

        """
        Senaryo: Faiss -1 (bulunamadı) dönerse.
        Beklenen: Hata vermemesi ve listeye eklememesi.
        """
        mock_json.return_value = ["doc1_0"]
        mock_index=MagicMock()
        mock_faiss.read_index.return_value = mock_index
        
        retriever=VectorRetriever(self.index_path, self.mock_chunk_store, self.mock_embedder, top_k=2)
        
        context=RagContext("q")
        self.mock_embedder.embed.return_value = np.array([1.0])
        
        # Faiss -1 döndürürse (veya index sınırları dışı)
        # Örnek: İlk eleman geçerli (0), ikinci eleman geçersiz (-1)
        mock_indices=np.array([[0, -1]], dtype='int64')
        mock_distances=np.array([[0.9, 0.0]], dtype='float32')
        mock_index.search.return_value = (mock_distances, mock_indices)

        # Store sadece doc1'i tanır
        chunk1=MagicMock(doc_id="doc1")
        self.mock_chunk_store.get_chunk.return_value = chunk1

        retriever.process(context)
        
        # Sadece geçerli olan (index 0) eklenmeli
        self.assertEqual(len(context.retrieved_docs), 1)
        self.assertEqual(context.retrieved_docs[0].doc_id, "doc1")

if __name__ == '__main__':
    unittest.main()