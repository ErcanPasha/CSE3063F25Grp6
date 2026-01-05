import unittest
from unittest.mock import MagicMock
import numpy as np

from com.marmara.rag.pipeline.impl.CosineReranker import CosineReranker
from com.marmara.rag.stage import RagContext

class TestCosineReranker(unittest.TestCase):

    def setUp(self) -> object:
        self.mock_embedder = MagicMock()
        self.reranker = CosineReranker(self.mock_embedder)
        
        # Test için basit bir RagContext
        self.context = RagContext("test query")
        # Eğer RagContext içinde retrieved_hits kullanıyorsan burayı güncellemelisin
        # self.context.retrieved_hits = [] 

    def test_rerank_sorting_logic(self) -> object:
        """
        Senaryo: 2 belge var. Biri benzer, biri benzemez.
        """
        # 1. Mock Vektörler
        query_vec = np.array([1, 0, 0], dtype='float32')
        doc1_vec = np.array([1, 0, 0], dtype='float32') # Benzer
        doc2_vec = np.array([0, 1, 0], dtype='float32') # Alakasız

        # 2. Embedder Mock Ayarı
        # Sıralama: [Query, Doc2, Doc1] (Çünkü listeye doc2, doc1 sırasıyla veriyoruz)
        self.mock_embedder.embed.side_effect = [query_vec, doc2_vec, doc1_vec]
        
        doc1 = MagicMock()
        doc1.chunk.text = "Tam eşleşme"  
        doc1.chunk.doc_id = "d1"       
        doc1.score = 0.0               # Başlangıç skoru
        
        doc2 = MagicMock()
        doc2.chunk.text = "Alakasız"
        doc2.chunk.doc_id = "d2"
        doc2.score = 0.0

        # Listeye ters sırada (Doc2 önce) veriyoruz ki Reranker düzeltsin
        self.context.set_retrieved_hits([doc2, doc1])

        # 4. Çalıştır
        self.reranker.rerank(self.context)

        # 5. Kontrol Et
        results = self.context.get_ranked_hits()
        self.assertEqual(len(results), 2)
        self.assertEqual(results[0].chunk.doc_id, "d1") # En yüksek skorlu (d1) başta mı?
        self.assertEqual(results[1].chunk.doc_id, "d2") # Düşük skorlu (d2) sonda mı?

    def test_empty_docs(self) -> object:
        """Senaryo: Hiç doküman yok."""
        if hasattr(self.context, 'set_retrieved_hits'):
            self.context.set_retrieved_hits([])
        else:
            self.context.retrieved_docs = []
            
        self.reranker.rerank(self.context)
        
        # Sonuç boş olmalı
        if hasattr(self.context, 'get_ranked_hits'):
             self.assertEqual(len(self.context.get_ranked_hits()), 0)
        else:
             self.assertEqual(len(self.context.retrieved_docs), 0)

    def test_empty_query(self) -> object:
        """Senaryo: Sorgu boş."""
        self.context.question = "" 
        
        self.reranker.rerank(self.context)
        
        # Embedder hiç çağrılmamalı
        self.mock_embedder.embed.assert_not_called()

if __name__ == '__main__':
    unittest.main()