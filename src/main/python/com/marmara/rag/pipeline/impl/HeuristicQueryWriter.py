import re
from typing import Set, List, Dict, Optional

# --- DÜZELTİLEN IMPORTLAR ---
# interface.py dosyasından IQueryWriter SINIFINI (class) çekiyoruz.
# Eğer 'import ... interface' derseniz modül gelir, hata alırsınız.
from com.marmara.rag.pipeline.interface import IQueryWriter
from com.marmara.rag.model import Intent
from com.marmara.rag.data import KeywordIndex
# -----------------------------

class HeuristicQueryWriter(IQueryWriter):

    def __init__(self, stopwords: Set[str], intent_boosters: Dict[Intent, Set[str]], max_terms: int):
        self.stopwords = set(stopwords) if stopwords else set()
        self.intent_boosters = intent_boosters if intent_boosters else {}
        self.max_terms = max_terms

    def write(self, question: str, intent: Optional[Intent]) -> List[str]:
        result = []
        unique = {}

        # Add intent boosters
        if intent is not None and intent in self.intent_boosters:
            for booster in self.intent_boosters[intent]:
                unique[booster] = None 

        # Tokenize the question
        # Regex (re) modülü burada kullanılıyor
        tokens = re.split(r'\W+', question.lower())

        for token in tokens:
            token = token.strip()

            if len(token) <= 1 or token in self.stopwords:
                continue

            # Optional basic stemming
            token = self._simple_stem(token)
            unique[token] = None

        # Keep top N tokens
        count = 0
        for term in unique.keys():
            if count >= self.max_terms:
                break
            result.append(term)
            count += 1
      
        return result

    def _simple_stem(self, token: str) -> str:
        if token.endswith("ing") and len(token) > 4:
            return token[:-3]
        if token.endswith("ed") and len(token) > 3:
            return token[:-2]
        if token.endswith("s") and len(token) > 2:
            return token[:-1]
        return token