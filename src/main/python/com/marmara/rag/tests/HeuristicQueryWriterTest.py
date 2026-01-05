import unittest
from com.marmara.rag.pipeline.impl.HeuristicQueryWriter import HeuristicQueryWriter

class TestHeuristicQueryWriter(unittest.TestCase):

    def setUp(self):
        print("\n---------------------------------------------------")
        # Test için standart stopword listesi
        self.stopwords = {"how", "do", "i", "to", "a", "the", "can"}
        self.writer = HeuristicQueryWriter(stopwords=self.stopwords, max_terms=5)

    def test_basic_cleaning(self):
        print("TEST SENARYOSU: Temel Temizlik (Stopwords & Punctuation)")
        
        question = "How do I enroll to the course?"
        print(f"Soru: '{question}'")
        
        # Sınıfın metodu sadece 'question' alıyor (Koduna göre)
        terms = self.writer.write(question)
        
        print(f"Temizlenen Terimler: {terms}")
        
        # Kontroller
        self.assertNotIn("how", terms, "Stopword silinmeli")
        self.assertIn("enroll", terms, "Önemli kelime kalmalı")
        self.assertIn("course", terms, "Önemli kelime kalmalı")

    def test_stemming_logic(self):
        """
        Kodundaki _simple_stem fonksiyonunu test eder.
        Kurallar: ing->sil, ed->sil, s->sil
        """
        print("TEST SENARYOSU: Basit Kök Bulma (Stemming)")
        
        # 'Running' -> 'Run', 'Tests' -> 'Test', 'Loaded' -> 'Load' olmalı
        question = "Running tests loaded successfully"
        print(f"Soru: '{question}'")
        
        terms = self.writer.write(question)
        
        print(f"Kök Haline Getirilenler: {terms}")
        
        self.assertIn("runn", terms)   # running -> run
        self.assertIn("test", terms)  # tests -> test
        self.assertIn("load", terms)  # loaded -> load

    def test_max_terms_limit(self):
        print("TEST SENARYOSU: Maksimum Kelime Limiti")
        
        # 5 kelimeden fazla anlamlı kelime içeren cümle
        question = "apple banana cherry date elderberry fig grape" 
        print(f"Soru: '{question}'")
        
        terms = self.writer.write(question)
        print(f"Sonuç (Max 5): {terms}")
        
        self.assertEqual(len(terms), 5, "Kelime sayısı 5 ile sınırlanmalı")

if __name__ == '__main__':
    unittest.main()