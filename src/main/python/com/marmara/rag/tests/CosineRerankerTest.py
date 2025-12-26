import unittest
from unittest.mock import MagicMock
import numpy as np

# Sınıfların import yolları (projene göre düzenle)
from com.marmara.rag.pipeline.impl.CosineReranker import CosineReranker
from com.marmara.rag.stage import RagContext

class TestCosineReranker(unittest.TestCase):

    def setUp(self) -> object:

        self.mock_embedder=MagicMock()
        self.reranker=CosineReranker(self.mock_embedder)
        
        # Test için basit bir RagContext
        self.context=RagContext("test query")
        self.context.retrieved_docs = []

    def test_rerank_sorting_logic(self) -> object:

        """
        Senaryo: 2 belge var. Biri sorguya çok benzer (vektörler aynı yönlü), 
        diğeri benzemez (dik veya zıt).
        Beklenen: Benzer olanın listenin başına gelmesi.
        """
        # 1. Mock Vektörler (Normalize edilmiş varsayalım)
        query_vec=np.array([1, 0, 0], dtype='float32') # X ekseni
        
        # Doc1: Sorguyla aynı yön (Score ~1.0)
        doc1_vec=np.array([1, 0, 0], dtype='float32')
        # Doc2: Sorguya dik (Score ~0.0)
        doc2_vec=np.array([0, 1, 0], dtype='float32')

        # 2. Embedder Mock Ayarı
        # embedder.embed çağrıldığında sırayla bunları dönsün:
        # [query, doc1_text, doc2_text]
        self.mock_embedder.embed.side_effect = [query_vec, doc1_vec, doc2_vec]

        # 3. Dökümanları Hazırla
        doc1=MagicMock()
        doc1.text = "Tam eşleşme"
        doc1.doc_id = "d1"
        
        doc2=MagicMock()
        doc2.text = "Alakasız"
        doc2.doc_id = "d2"

        # Rastgele sırayla verelim (Doc2 önce)
        self.context.retrieved_docs = [doc2, doc1]

        # 4. Çalıştır
        self.reranker.process(self.context)

        # 5. Kontrol Et
        # Doc1 (Skor 1.0) listenin başına gelmeli
        self.assertEqual(self.context.retrieved_docs[0].doc_id, "d1")
        self.assertEqual(self.context.retrieved_docs[1].doc_id, "d2")
        
        # Skorların atandığını kontrol et (metadata veya score attribute varsa)
        # Eğer CosineReranker score'u doc objesine yazıyorsa burada assert edebilirsin.

    def test_empty_docs(self) -> object:

        """
        Senaryo: Hiç doküman yok.
        Beklenen: Hata vermeden çıkması.
        """
        self.context.retrieved_docs = []
        self.reranker.process(self.context)
        self.assertEqual(len(self.context.retrieved_docs), 0)

    def test_empty_query(self) -> object:

        """
        Senaryo: Sorgu boş.
        Beklenen: İşlem yapmaması.
        """
        self.context.query = ""
        self.reranker.process(self.context)
        # Embedder hiç çağrılmamalı
        self.mock_embedder.embed.assert_not_called()

if __name__ == '__main__':
    unittest.main()