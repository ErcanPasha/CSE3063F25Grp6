from typing import List
import unittest
from unittest.mock import MagicMock, call, patch

# Test edilecek sınıf
from com.marmara.rag.data.KeywordIndexer import KeywordIndexer

from com.marmara.rag.data import IndexEntry

class TestKeywordIndexer(unittest.TestCase):

    def setUp(self) -> object:

        """Her testten önce çalışacak ortak hazırlıklar."""
<<<<<<< HEAD
        self.mock_keyword_index = MagicMock()
        self.mock_chunk_store = MagicMock()
        
        self.indexer = KeywordIndexer(
=======
        # 1. Bağımlılıkları Mockla
        self.mock_keyword_index=MagicMock()
        self.mock_chunk_store=MagicMock()
        
        # 2. Test edilen sınıfı başlat
        self.indexer=KeywordIndexer(
>>>>>>> d062c0e0958d57ac54477e33ab12a94009f29e13
            self.mock_keyword_index, 
            self.mock_chunk_store
        )

    def test_index(self) -> object:

        """
        Senaryo: Store'da geçerli bir chunk var.
        Beklenen: Kelimelerin ayrıştırılması, sayılarak index'e eklenmesi ve save çağrısı.
        """
<<<<<<< HEAD
        chunk_text = "Kalem masa kalem kitap" 
        mock_chunk = MagicMock()
=======
        # --- Hazırlık ---
        # "kalem" kelimesi 2 kez, "kitap" 1 kez geçiyor.
        chunk_text: str = "Kalem masa kalem kitap" 
        mock_chunk=MagicMock()
>>>>>>> d062c0e0958d57ac54477e33ab12a94009f29e13
        mock_chunk.text = chunk_text
        mock_chunk.doc_id = "doc_1"
        mock_chunk.chunk_id = 101
        
        # Store bu chunk'ı dönecek
        self.mock_chunk_store.get_all_chunks.return_value = [mock_chunk]

        # --- Çalıştırma ---
        self.indexer.index()

        # --- Kontroller ---
        # save metodunun çağrıldığını doğrula
        self.mock_keyword_index.save.assert_called_once()

        # add_entry metodunun doğru argümanlarla çağrıldığını doğrula
        # "kalem", "masa" ve "kitap" için çağrılmalı.
        # Not: Set kullanıldığı için sırası garanti olmayabilir, bu yüzden 'any_order' kontrolü yapıyoruz.
        
        # Çağrı listesini al
        calls: object = self.mock_keyword_index.add_entry.call_args_list
        
        # 'kalem' kelimesi için kontrol (count=2 olmalı)
        found_kalem: bool = False
        for args, _ in calls:
            word, entry = args
            if word == "kalem":
                self.assertEqual(entry.doc_id, "doc_1")
                self.assertEqual(entry.chunk_id, 101)
                self.assertEqual(entry.count, 2) # "Kalem ... kalem" -> 2
                found_kalem: bool = True
        self.assertTrue(found_kalem, "'kalem' kelimesi indekse 2 sayısıyla eklenmeliydi.")

        # 'kitap' kelimesi için kontrol (count=1 olmalı)
        found_kitap: bool = False
        for args, _ in calls:
            word, entry = args
            if word == "kitap":
                self.assertEqual(entry.count, 1)
                found_kitap: bool = True
        self.assertTrue(found_kitap, "'kitap' kelimesi indekse eklenmeliydi.")

    def test_index_with_empty_store(self) -> object:

        """
        Senaryo: Chunk store boş.
        Beklenen: add_entry hiç çağrılmamalı ama save çağrılmalı (boş indexi kaydetmek için).
        """
        self.mock_chunk_store.get_all_chunks.return_value = []

        self.indexer.index()

        # Hiçbir kelime eklenmemeli
        self.mock_keyword_index.add_entry.assert_not_called()
        
        # Yine de kaydetmeli (Boş dosyayı güncellemek veya oluşturmak için)
        self.mock_keyword_index.save.assert_called_once()

    def test_index_case_sensitivity(self) -> object:

        """
        Senaryo: Büyük/Küçük harf karışık metin.
        Beklenen: Hepsinin küçük harfe çevrilip sayılması.
        """
        mock_chunk=MagicMock()
        mock_chunk.text = "Elma elma ELMA" # Hepsi aynı kelime sayılmalı
        mock_chunk.doc_id = "d1"
        mock_chunk.chunk_id = 1
        
        self.mock_chunk_store.get_all_chunks.return_value = [mock_chunk]

        self.indexer.index()

        # 'elma' için tek bir çağrı yapılmalı ve sayısı 3 olmalı
        # (veya implementasyon mantığına göre set() döngüsü içinde 1 kere çağrılmalı)
        
        calls: object = self.mock_keyword_index.add_entry.call_args_list
        # Çağrılan kelimelerin listesi
        words_called: List[object] = [args[0] for args, _ in calls]
        
        self.assertIn("elma", words_called)
        self.assertNotIn("Elma", words_called)
        self.assertNotIn("ELMA", words_called)

        # Count kontrolü
        for args, _ in calls:
            word, entry = args
            if word == "elma":
                self.assertEqual(entry.count, 3)

if __name__ == '__main__':
    unittest.main()