import sys
import os
import unittest
import json
from unittest.mock import MagicMock, patch, mock_open

# --- PATH HACK ---
# Dosyanın nerede olduguna bakmaksizin com paketini bulmasini saglar
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, "../../../../../"))
if project_root not in sys.path:
    sys.path.insert(0, project_root)
# -----------------

from com.marmara.rag.main.EvalHarness import EvalHarness

class TestEvalHarness(unittest.TestCase):

    def setUp(self) -> None:
        """Her testten önce temiz bir EvalHarness nesnesi oluştur."""
        self.harness = EvalHarness()

    @patch('os.path.exists')
    def test_missing_files(self, mock_exists):
        """
        Senaryo: Giriş dosyaları (results veya ground_truth) diskte yok.
        Beklenen: Metodun çökmeden işlemi durdurması (Early Return).
        """
        # Dosya yokmuş gibi davran
        mock_exists.return_value = False
        
        # Dosya açmayı (open) izlemek için patchleyelim, çağrılmamalı.
        with patch('builtins.open', mock_open()) as mock_file:
            self.harness.evaluate("sonuc.json", "dogru_cevap.json")
            
            # Dosya yoksa 'open' hiç çağrılmamalıdır.
            mock_file.assert_not_called()

    @patch('json.dump') # Rapor kaydını yakalamak için
    @patch('json.load') # Dosya okumayı yakalamak için
    @patch('builtins.open', new_callable=mock_open) # Dosya açmayı taklit etmek için
    @patch('os.path.exists') # Dosya varlık kontrolünü geçmek için
    def test_perfect_accuracy(self, mock_exists, mock_file, mock_load, mock_dump):
        """
        Senaryo: %100 Doğruluk. Tüm cevaplar Ground Truth ile eşleşiyor.
        Beklenen: Accuracy %100, Latency ortalaması doğru hesaplanmalı.
        """
        # 1. Dosyalar var desin
        mock_exists.return_value = True

        # 2. json.load çağrıldığında sırasıyla bu verileri dönsün (Side Effect)
        # İlk çağrı: results.json
        # İkinci çağrı: ground_truth.json
        mock_results = [
            {"id": "q1", "top_hit_id": "chunk_A", "latency_ms": 100},
            {"id": "q2", "top_hit_id": "chunk_B", "latency_ms": 200}
        ]
        mock_ground_truth = [
            {"id": "q1", "expected_chunk_id": "chunk_A"},
            {"id": "q2", "expected_chunk_id": "chunk_B"}
        ]
        
        mock_load.side_effect = [mock_results, mock_ground_truth]

        # 3. Metodu çalıştır
        self.harness.evaluate("dummy_results.json", "dummy_gt.json")

        # 4. json.dump'a giden raporu yakala ve kontrol et
        # dump(report, file, ...) şeklinde çağrılır. İlk argüman rapordur.
        args, _ = mock_dump.call_args
        generated_report = args[0]
        metrics = generated_report["evaluation_metrics"]

        self.assertEqual(metrics["simple_accuracy"], "%100.00", "Accuracy %100 olmalıydı.")
        self.assertEqual(metrics["successful_retrievals"], 2, "2 başarılı cevap olmalıydı.")
        self.assertEqual(metrics["average_latency_ms"], "150.00", "Ortalama gecikme (100+200)/2 = 150 olmalıydı.")

    @patch('json.dump')
    @patch('json.load')
    @patch('builtins.open', new_callable=mock_open)
    @patch('os.path.exists')
    def test_mixed_accuracy(self, mock_exists, mock_file, mock_load, mock_dump):
        """
        Senaryo: Karışık sonuçlar. Biri doğru, biri yanlış.
        Beklenen: Accuracy %50 olmalı.
        """
        mock_exists.return_value = True
        
        # q1 DOĞRU (chunk_A == chunk_A)
        # q2 YANLIŞ (chunk_WRONG != chunk_B)
        mock_results = [
            {"id": "q1", "top_hit_id": "chunk_A", "latency_ms": 50},
            {"id": "q2", "top_hit_id": "chunk_WRONG", "latency_ms": 50}
        ]
        mock_ground_truth = [
            {"id": "q1", "expected_chunk_id": "chunk_A"},
            {"id": "q2", "expected_chunk_id": "chunk_B"}
        ]
        mock_load.side_effect = [mock_results, mock_ground_truth]

        self.harness.evaluate("res.json", "gt.json")

        args, _ = mock_dump.call_args
        metrics = args[0]["evaluation_metrics"]

        self.assertEqual(metrics["simple_accuracy"], "%50.00", "Biri yanlış olduğu için başarı %50 olmalı.")
        self.assertEqual(metrics["successful_retrievals"], 1)

    @patch('json.dump')
    @patch('json.load')
    @patch('builtins.open', new_callable=mock_open)
    @patch('os.path.exists')
    def test_empty_files(self, mock_exists, mock_file, mock_load, mock_dump):
        """
        Senaryo: Dosyalar boş (veya soru listesi boş).
        Beklenen: Sıfıra bölme hatası (ZeroDivisionError) almadan 0 dönmeli.
        """
        mock_exists.return_value = True
        mock_load.side_effect = [[], []] # İki dosya da boş liste dönüyor

        # Hata vermeden çalışmalı
        try:
            self.harness.evaluate("empty.json", "empty.json")
        except ZeroDivisionError:
            self.fail("Boş liste ile çalışırken ZeroDivisionError oluştu!")

        args, _ = mock_dump.call_args
        metrics = args[0]["evaluation_metrics"]

        self.assertEqual(metrics["simple_accuracy"], "%0.00")
        self.assertEqual(metrics["total_questions"], 0)

if __name__ == '__main__':
    unittest.main()