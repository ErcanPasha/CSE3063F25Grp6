import sys
import os
import unittest
import json
from unittest.mock import MagicMock, patch, mock_open

# --- PATH HACK ---
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, "../../../../../"))
if project_root not in sys.path:
    sys.path.insert(0, project_root)
# -----------------

from com.marmara.rag.main.BatchProcessor import BatchProcessor

class TestBatchProcessor(unittest.TestCase):

    def setUp(self) -> None:
        """Her testten önce Mock bir Orchestrator yarat."""
        self.mock_orchestrator = MagicMock()
        # Orchestrator'ın run metodu her çağrıldığında sabit bir cevap dönsün
        self.mock_orchestrator.run.return_value = "Mock Cevap: Ders kaydı OBS'den yapılır."
        
        self.processor = BatchProcessor(self.mock_orchestrator)

    @patch("builtins.open", new_callable=mock_open)
    @patch("json.load")
    @patch("json.dump")
    def test_process_success(self, mock_dump, mock_load, mock_file):
        """
        Senaryo: İçinde 2 soru olan geçerli bir JSON dosyası işleniyor.
        Beklenen: Orchestrator 2 kez çalışmalı ve sonuç dosyasına 2 kayıt yazılmalı.
        """
        # 1. Okunacak sahte veri (Input JSON)
        fake_input_data = [
            {"id": "q1", "question": "Sınavlar ne zaman?"},
            {"id": "q2", "question": "Yaz okulu var mı?"}
        ]
        mock_load.return_value = fake_input_data

        # 2. Metodu çalıştır
        self.processor.process_file("input.json", "output.json")

        # 3. KONTROLLER
        
        # A) Orchestrator 2 kere çağrıldı mı?
        self.assertEqual(self.mock_orchestrator.run.call_count, 2)
        
        # B) İlk soru doğru parametreyle gitti mi?
        self.mock_orchestrator.run.assert_any_call("Sınavlar ne zaman?")
        
        # C) Dosyaya yazılan veriyi kontrol et
        args, _ = mock_dump.call_args
        results_written = args[0] # json.dump(DATA, file) -> ilk argüman
        
        self.assertEqual(len(results_written), 2, "Çıktı listesinde 2 eleman olmalı.")
        self.assertEqual(results_written[0]["id"], "q1")
        self.assertEqual(results_written[0]["answer"], "Mock Cevap: Ders kaydı OBS'den yapılır.")
        self.assertIn("latency_ms", results_written[0], "Latency değeri eklenmeli.")

    @patch("builtins.open", side_effect=FileNotFoundError("Dosya Yok"))
    def test_file_not_found(self, mock_file):
        """
        Senaryo: Girilen dosya yolu yanlış.
        Beklenen: Programın çökmemesi, hatayı yakalayıp ekrana basması.
        """
        # Hata fırlatmadan (exception raise etmeden) bitirmeli
        try:
            self.processor.process_file("olmayan_dosya.json", "out.json")
        except Exception:
            self.fail("FileNotFoundError yakalanmadı, program çöktü!")

if __name__ == "__main__":
    unittest.main()