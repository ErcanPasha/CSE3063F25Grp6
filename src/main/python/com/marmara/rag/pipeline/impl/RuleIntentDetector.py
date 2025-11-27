import re
from typing import Dict, Set, List
from com.marmara.rag.pipeline.interface import IIntentDetector
# Intent Enum'ının yerini varsayıyoruz, kendi projene göre düzenleyebilirsin
# from rag.model.intent import Intent 

class RuleIntentDetector(IIntentDetector):
    """
    Java'daki RuleIntentDetector sınıfının Python portu.
    Kural tabanlı (keyword matching) niyet tespiti yapar.
    """

    def __init__(self, keywords: Dict[object, Set[str]]):
        """
        :param keywords: Intent -> Set of Strings (Anahtar kelimeler) haritası
        """
        # Java: this.keywords = keywords;
        self.keywords = keywords

    def detect(self, question: str):
        # 1. Tokenization (Soruyu kelimelere ayırma)
        # Java: question.toLowerCase().split("\\W+")
        # Python: re.split kullanarak alfanümerik olmayan karakterlerden bölüyoruz.
        # list comprehension ile boş stringleri ('') eliyoruz.
        tokens = [t for t in re.split(r'\W+', question.lower()) if t]

        # 2. Skorları Başlatma
        # Java: scores.put(i, 0);
        scores = {intent: 0 for intent in self.keywords}

        # 3. Puanlama (Counting Matches)
        for token in tokens:
            for intent, keyword_set in self.keywords.items():
                if token in keyword_set:
                    scores[intent] += 1

        # 4. En İyiyi Seçme (Finding Best)
        # Varsayılan olarak Unknown (Bilinmeyen) döndür
        # Not: Enum yapında Intent.Unknown olduğundan emin olmalısın.
        # Eğer Enum class'ı import ettiysen: best = Intent.Unknown
        best_intent = None # Veya Intent.Unknown
        best_score = 0

        for intent, score in scores.items():
            if score > best_score:
                best_score = score
                best_intent = intent
        
        # Eğer hiç puan yoksa ve best_intent hala None ise, Unknown döndür
        if best_intent is None:
            # Burası senin Intent Enum yapına göre değişir, örn: Intent.Unknown
            return "Unknown" 

        return best_intent