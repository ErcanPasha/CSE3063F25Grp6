from typing import List
import unittest
from unittest.mock import MagicMock, patch, mock_open
import numpy as np
import json
import os

from com.marmara.rag.pipeline.impl.VectorRetriever import VectorRetriever
from com.marmara.rag.stage import RagContext

class TestVectorRetriever(unittest.TestCase):

    def setUp(self) -> object:
        self.index_path: str = "metadata/test.index"
        self.top_k: int = 2
        
        self.mock_chunk_store = MagicMock()
        self.mock_embedder = MagicMock()

    @patch("com.marmara.rag.pipeline.impl.VectorRetriever.faiss")
    @patch("builtins.open", new_callable=mock_open, read_data='["doc1_0", "doc2_1"]')
    @patch("json.load")
    @patch("os.path.exists")
    @patch("os.path.getsize")
    def test_retrieve_happy_path(self, mock_getsize, mock_exists, mock_json_load, mock_file, mock_faiss) -> object:
        """
        Senaryo: Index yüklenir, sorgu atılır ve Faiss sonuç döner.
        """
        # --- OS Path Mock Ayarları ---
        mock_exists.return_value = True
        mock_getsize.return_value = 100

        # --- Diğer Mock Ayarları ---
        id_list = ["doc1_0", "doc2_1", "doc3_2"]
        mock_json_load.return_value = id_list
        
        mock_index_instance = MagicMock()
        mock_faiss.read_index.return_value = mock_index_instance
        
        retriever = VectorRetriever(self.index_path, self.mock_chunk_store, self.mock_embedder, self.top_k)

        # --- Retrieve Süreci ---
        context = RagContext("test query")
        
        # A. Embedder
        fake_query_vec = np.array([0.1, 0.2], dtype='float32')
        self.mock_embedder.embed.return_value = fake_query_vec
        
        # B. Faiss Search
        mock_indices = np.array([[0, 1]], dtype='int64') 
        mock_distances = np.array([[0.5, 0.4]], dtype='float32')
        mock_index_instance.search.return_value = (mock_distances, mock_indices)

        # C. ChunkStore
        chunk1 = MagicMock(doc_id="doc1", chunk_id=0, text="Chunk 1")
        chunk2 = MagicMock(doc_id="doc2", chunk_id=1, text="Chunk 2")
        
        def get_chunk_side_effect(doc_id, chunk_id):
            if doc_id == "doc1" and chunk_id == 0: return chunk1
            if doc_id == "doc2" and chunk_id == 1: return chunk2
            return None
        self.mock_chunk_store.get_chunk.side_effect = get_chunk_side_effect

        # --- Çalıştır ---
        retriever.retrieve(context)

        # --- Kontroller ---
        self.mock_embedder.embed.assert_called_with("test query")
        
        results = context.get_retrieved_hits()
        
        self.assertEqual(len(results), 2)
        
        # --- DÜZELTME BURADA YAPILDI (.chunk eklendi) ---
        self.assertEqual(results[0].chunk.doc_id, "doc1")
        self.assertEqual(results[1].chunk.doc_id, "doc2")

    @patch("com.marmara.rag.pipeline.impl.VectorRetriever.faiss")
    @patch("builtins.open", new_callable=mock_open, read_data='[]')
    @patch("json.load")
    @patch("os.path.exists")
    @patch("os.path.getsize")
    def test_retrieve_ignores_invalid_indices(self, mock_getsize, mock_exists, mock_json, mock_file, mock_faiss) -> object:
        """
        Senaryo: Faiss -1 (bulunamadı) dönerse.
        """
        mock_exists.return_value = True
        mock_getsize.return_value = 100

        mock_json.return_value = ["doc1_0"]
        mock_index = MagicMock()
        mock_faiss.read_index.return_value = mock_index
        
        retriever = VectorRetriever(self.index_path, self.mock_chunk_store, self.mock_embedder, top_k=2)
        
        context = RagContext("q")
        self.mock_embedder.embed.return_value = np.array([1.0], dtype='float32')
        
        mock_indices = np.array([[0, -1]], dtype='int64')
        mock_distances = np.array([[0.9, 0.0]], dtype='float32')
        mock_index.search.return_value = (mock_distances, mock_indices)

        chunk1 = MagicMock(doc_id="doc1")
        self.mock_chunk_store.get_chunk.return_value = chunk1

        retriever.retrieve(context)
        
        results = context.get_retrieved_hits()

        self.assertEqual(len(results), 1)
        
        # --- DÜZELTME BURADA DA YAPILDI (.chunk eklendi) ---
        self.assertEqual(results[0].chunk.doc_id, "doc1")

if __name__ == '__main__':
    unittest.main()