import unittest
import math
from typing import Dict

# Sınıfın yolunu projene göre ayarla
from com.marmara.rag.pipeline.impl.TfIdfEmbeddingProvider import TfIdfEmbeddingProvider

class TestTfIdfEmbeddingProvider(unittest.TestCase):

    def setUp(self):
        print("\n---------------------------------------------------")
        self.provider = TfIdfEmbeddingProvider()

    def test_training_logic(self):
        """
        Senaryo: 3 dokümanla eğitim yapılıyor.
        Beklenen: Sık geçen kelimenin (apple) IDF puanı düşük, 
                  nadir geçen kelimenin (cherry) IDF puanı yüksek olmalı.
        """
        print("TEST SENARYOSU: TF-IDF Eğitimi (Training)")
        
        # 3 Dokümanlık küçük bir korpus
        # "apple" hepsinde var (Önemsiz)
        # "banana" 2 tanesinde var (Orta)
        # "cherry" sadece 1 tanesinde var (Çok Önemli/Ayırt Edici)
        corpus = [
            "apple banana",
            "apple banana orange",
            "apple cherry"
        ]

        self.provider.train(corpus)
        
        idf_map = self.provider.get_state()
        print(f"Eğitim Seti: {corpus}")
        print(f"Hesaplanan IDF Haritası: {idf_map}")

        # Kontroller
        # Apple her yerde geçtiği için IDF'si en düşük olmalı
        # Cherry en nadir olduğu için IDF'si en yüksek olmalı
        self.assertLess(idf_map['apple'], idf_map['banana'])
        self.assertLess(idf_map['banana'], idf_map['cherry'])
        
        self.assertTrue(self.provider.is_trained, "Eğitim sonrası flag True olmalı")

    def test_embedding_normalization(self):
        """
        Senaryo: Bir metin vektöre çevriliyor.
        Beklenen: Çıkan vektörün L2 Normu (kareleri toplamının karekökü) 1.0'a çok yakın olmalı.
        """
        print("TEST SENARYOSU: Vektör Normalizasyonu")
        
        # Önce eğit
        self.provider.train(["hello world", "hello python"])
        
        # Vektörleştir
        input_text = "hello world"
        vector = self.provider.embed(input_text)
        
        print(f"Girdi: '{input_text}'")
        print(f"Üretilen Vektör: {vector}")

        # L2 Norm Hesabı: sqrt(x^2 + y^2 + ...)
        sum_squares = sum(val * val for val in vector.values())
        norm = math.sqrt(sum_squares)
        
        print(f"Vektör Boyu (Norm): {norm}")

        # Floating point hataları için almostEqual kullanıyoruz
        self.assertAlmostEqual(norm, 1.0, places=5, msg="Vektör normalize edilmemiş!")

    def test_unknown_words(self):
        """
        Senaryo: Eğitim setinde HİÇ olmayan kelimelerle dolu bir cümle geliyor.
        Beklenen: Boş vektör veya sadece bilinenlerin olduğu vektör dönmeli, hata vermemeli.
        """
        print("TEST SENARYOSU: Bilinmeyen Kelimeler (OOV)")
        
        # Sadece 'elma' ve 'armut' kelimelerini öğreniyor
        self.provider.train(["elma armut"])
        
        # Test cümlesi: 'elma' biliniyor, 'uzaylı' bilinmiyor
        text = "elma uzaylı"
        vector = self.provider.embed(text)
        
        print(f"Eğitim: ['elma armut']")
        print(f"Sorgu: '{text}'")
        print(f"Vektör: {vector}")
        
        self.assertIn("elma", vector)
        self.assertNotIn("uzaylı", vector) # Bilinmeyen kelime vektörde olmamalı (veya 0 olmalı)

    def test_state_save_load(self):
        """
        Senaryo: Eğitilmiş bir modelin beyni (IDF map) başka bir instance'a aktarılıyor.
        Beklenen: Yeni instance eğitim yapmadan embed edebilmeli.
        """
        print("TEST SENARYOSU: State Kaydetme/Yükleme")
        
        # Provider 1: Eğitiliyor
        provider1 = TfIdfEmbeddingProvider()
        provider1.train(["test data"])
        state = provider1.get_state()
        
        # Provider 2: Boş başlatılıyor ama state yükleniyor
        provider2 = TfIdfEmbeddingProvider()
        provider2.set_state(state)
        
        print(f"Aktarılan State: {state}")
        
        # Provider 2 çalışmalı
        vector = provider2.embed("test")
        self.assertTrue(len(vector) > 0, "State yüklendikten sonra embed çalışmalı")
        self.assertTrue(provider2.is_trained)

if __name__ == '__main__':
    unittest.main()