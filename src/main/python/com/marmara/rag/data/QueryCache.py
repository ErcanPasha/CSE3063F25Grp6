import json
import os

class QueryCache:
    """
    Sorgu sonuclarini onbellege alarak sistem performansini artirir.
    Ayni sorular soruldugunda pipeline calistirilmadan sonuc donulur.
    """
    def __init__(self, cache_file="metadata/query_cache.json"):
        self.cache_file = cache_file
        self.cache = self._load_cache()

    def _load_cache(self):
        if os.path.exists(self.cache_file):
            try:
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return {}
        return {}

    def get_answer(self, question: str):
        # Kucuk/buyuk harf duyarliligini ortadan kaldirarak kontrol et
        return self.cache.get(question.lower().strip())

    def put_answer(self, question: str, answer: str):
        self.cache[question.lower().strip()] = answer
        self._save_cache()

    def _save_cache(self):
        with open(self.cache_file, 'w', encoding='utf-8') as f:
            json.dump(self.cache, f, ensure_ascii=False, indent=4)