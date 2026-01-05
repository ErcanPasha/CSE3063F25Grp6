import sys
import os
import unittest
from unittest.mock import MagicMock
from typing import List

# --- PATH HACK BAŞLANGICI ---
# Bu blok, dosyanın bulunduğu yerden 5 klasör yukarı çıkarak (src/main/python)
# proje kökünü Python'un arama yoluna ekler. Böylece import hataları önlenir.
current_dir = os.path.dirname(os.path.abspath(__file__))
# Yol: tests -> rag -> marmara -> com -> python -> (ROOT)
project_root = os.path.abspath(os.path.join(current_dir, "../../../../../"))
if project_root not in sys.path:
    sys.path.insert(0, project_root)
# --- PATH HACK BİTİŞİ ---

# Proje importları
from com.marmara.rag.pipeline.impl.SimpleReranker import SimpleReranker
from com.marmara.rag.stage.RagContext import RagContext
from com.marmara.rag.model.hit import Hit
from com.marmara.rag.model.chunk import Chunk

class TestSimpleReranker(unittest.TestCase):

    def setUp(self) -> None:
        """Her test metodundan önce çalışır, temiz ortam hazırlar."""
        # SimpleReranker varsayılan değerlerle başlatılır.
        self.reranker = SimpleReranker(proximity_range=15, proximity_bonus=5.0, title_bonus=3.0)
        
        # Test bağlamı (Context) oluşturulur
        self.context = RagContext("ders kaydı")
        # Reranker, 'query_terms' listesine baktığı için bunu set ediyoruz
        self.context.set_query_terms(["ders", "kaydı"])

    def create_mock_hit(self, text: str, title: str, initial_score: float = 1.0) -> Hit:
        """Test verisi (Hit ve Chunk) oluşturmak için yardımcı metod."""
        # Gerçek Chunk nesnesi yerine Mock kullanıyoruz
        chunk = MagicMock(spec=Chunk)
        chunk.text = text
        # Metadata içindeki başlık bilgisi SimpleReranker için kritiktir
        chunk.metadata = {"title": title}
        
        hit = MagicMock(spec=Hit)
        hit.chunk = chunk
        hit.score = initial_score
        return hit

    def test_title_bonus_applied(self) -> None:
        """Senaryo: Aranan kelime başlıkta geçiyor (Title Bonus)."""
        # "Ders" kelimesi başlıkta var
        hit = self.create_mock_hit(text="içerik metni", title="Ders Programı", initial_score=10.0)
        self.context.set_retrieved_hits([hit])

        self.reranker.rerank(self.context)

        # Beklenen: 10.0 + 3.0 (Title Bonus) = 13.0
        self.assertEqual(hit.score, 13.0, "Başlık bonusu eklenmedi.")

    def test_proximity_bonus_applied(self) -> None:
        """Senaryo: Kelimeler metin içinde birbirine yakın (Proximity Bonus)."""
        # "ders" ve "kaydı" yan yana, mesafe < 15
        hit = self.create_mock_hit(text="Bu dönem ders kaydı işlemleri başladı.", title="Genel", initial_score=10.0)
        self.context.set_retrieved_hits([hit])

        self.reranker.rerank(self.context)

        # Beklenen: 10.0 + 5.0 (Proximity Bonus) = 15.0
        self.assertEqual(hit.score, 15.0, "Yakınlık bonusu eklenmedi.")

    def test_proximity_fail_too_far(self) -> None:
        """Senaryo: Kelimeler metinde var ama araları çok açık (Bonus Yok)."""
        # Araya çok fazla karakter koyuyoruz
        long_text = "Ders" + (" x" * 20) + " kaydı" 
        hit = self.create_mock_hit(text=long_text, title="Genel", initial_score=10.0)
        self.context.set_retrieved_hits([hit])

        self.reranker.rerank(self.context)

        # Beklenen: Sadece başlangıç skoru (Bonus yok)
        self.assertEqual(hit.score, 10.0, "Uzak kelimelere yanlışlıkla bonus verildi.")

    def test_ranking_logic(self) -> None:
        """Senaryo: Yüksek puanlı olanın listenin en başına geçmesi."""
        # Düşük Puanlı
        hit_low = self.create_mock_hit("sıradan metin", "başlık yok", 5.0)
        # Yüksek Puanlı (Bonus alacak)
        hit_high = self.create_mock_hit("ders kaydı hemen yap", "Ders Kaydı", 5.0)

        # Listeye rastgele sırada ekle
        self.context.set_retrieved_hits([hit_low, hit_high])

        self.reranker.rerank(self.context)
        ranked = self.context.get_ranked_hits()

        # İlk sıradaki eleman yüksek puanlı olmalı
        self.assertEqual(ranked[0], hit_high, "Sıralama doğru yapılmadı.")
        self.assertGreater(ranked[0].score, ranked[1].score)

    def test_empty_input(self) -> None:
        """Senaryo: Boş liste veya veri olmaması durumu (Hata vermemeli)."""
        self.context.set_retrieved_hits([])
        
        try:
            self.reranker.rerank(self.context)
        except Exception as e:
            self.fail(f"Boş liste ile çalışırken hata oluştu: {e}")
            
        self.assertEqual(len(self.context.get_ranked_hits()), 0)

if __name__ == '__main__':
    unittest.main()