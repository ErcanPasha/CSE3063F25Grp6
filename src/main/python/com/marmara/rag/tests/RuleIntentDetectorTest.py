# src/rag/tests/test_rule_intent_detector.py

import pytest
from typing import Dict, List, Set

from com.marmara.rag.pipeline.impl import RuleIntentDetector
from com.marmara.rag.model.intent import Intent


class MockContext:
    def __init__(self, question: str) -> object:

        self.question: str = question
        self.intent: Intent | None = None


def test_registration_intent() -> object:

    context=MockContext("How can I drop a course?")

    detector=RuleIntentDetector({
        Intent.REGISTRATION: {"register", "add", "drop", "enroll"},
        Intent.STAFF_LOOKUP: {"staff", "email", "contact"},
        Intent.POLICY_FAQ: {"policy", "guideline", "rules"},
    })

    detected=detector.detect(context.question)
    assert detected == Intent.REGISTRATION


def test_staff_lookup_intent() -> object:

    context=MockContext("Who is the head of Computer Engineering department?")

    detector=RuleIntentDetector({
        Intent.REGISTRATION: {"register", "add", "drop", "enroll"},
        Intent.STAFF_LOOKUP: {"staff", "email", "contact", "department"},
        Intent.POLICY_FAQ: {"policy", "guideline", "rules"},
    })

    detected=detector.detect(context.question)
    assert detected == Intent.STAFF_LOOKUP


def test_unknown_intent() -> object:

    context=MockContext("Tell me a joke")

    detector=RuleIntentDetector({
        Intent.REGISTRATION: {"register", "add", "drop", "enroll"},
        Intent.STAFF_LOOKUP: {"staff", "email", "contact"},
        Intent.POLICY_FAQ: {"policy", "guideline", "rules"},
    })

    detected=detector.detect(context.question)
    assert detected == Intent.UNKNOWN
import unittest
from unittest.mock import MagicMock

# Sınıfların import yolları
from com.marmara.rag.pipeline.impl.RuleIntentDetector import RuleIntentDetector

class TestRuleIntentDetector(unittest.TestCase):

    def setUp(self) -> object:
        """
        Her testten önce çalışır.
        Burada 'Sahte' (Mock) bir LLM oluşturup Detector'a veriyoruz.
        Böylece test yaparken gerçek para/token harcamıyoruz.
        """
        # 1. Geçerli Tag Listesi (Artık Dictionary değil, Liste veriyoruz)
        self.valid_tags = [
            "Registration", 
            "Course_Info", 
            "Staff_Lookup", 
            "Exam_Calendar",
            "Announcements",
            "Student_Affairs"
        ]
        
        # 2. Mock LLM Provider Oluşturma
        self.mock_llm_provider = MagicMock()
        
        # 3. Sınıfı Başlatma (Dependency Injection)
        self.detector = RuleIntentDetector(self.valid_tags, self.mock_llm_provider)

    def test_detect_registration(self):
        """
        Senaryo: Kullanıcı kayıtla ilgili soruyor.
        Beklenen: LLM 'Registration' döndürürse, sınıf bunu listeye çevirmeli.
        """
        # LLM'in ne cevap vereceğini taklit ediyoruz
        self.mock_llm_provider.generate.return_value = "Registration"

        # Metodu çalıştır
        question = "How can I register for classes?"
        result = self.detector.detect(question)

        # LLM doğru prompt ile çağrıldı mı kontrol et
        self.mock_llm_provider.generate.assert_called_once()
        
        # Sonuç doğru mu?
        self.assertEqual(result, ["Registration"])

    def test_detect_multiple_tags(self):
        """
        Senaryo: LLM birden fazla tag öneriyor.
        Beklenen: Virgülle ayrılmış stringin listeye dönüşmesi.
        """
        # LLM cevabı: "Course_Info, Exam_Calendar"
        self.mock_llm_provider.generate.return_value = "Course_Info, Exam_Calendar"

        result = self.detector.detect("When is the exam for CSE101?")

        self.assertEqual(result, ["Course_Info", "Exam_Calendar"])

    def test_filter_invalid_tags(self):
        """
        Senaryo: LLM, sistemde olmayan uydurma bir tag döndürür.
        Beklenen: Sadece geçerli (valid) olanların kalması.
        """
        # 'Flying_Cars' bizim valid_tags listemizde yok!
        self.mock_llm_provider.generate.return_value = "Registration, Flying_Cars"

        result = self.detector.detect("How do I fly?")

        # 'Flying_Cars' elenmeli, sadece 'Registration' kalmalı
        self.assertEqual(result, ["Registration"])

    def test_fallback_on_empty_response(self):
        """
        Senaryo: LLM boş döndü veya hata verdi.
        Beklenen: Varsayılan (Fallback) taglerin dönmesi.
        """
        # LLM boş dönüyor
        self.mock_llm_provider.generate.return_value = ""

        result = self.detector.detect("Something weird")

        # Kodundaki fallback mantığı: ["Announcements", "Student_Affairs"]
        self.assertEqual(result, ["Announcements", "Student_Affairs"])

if __name__ == '__main__':
    unittest.main()