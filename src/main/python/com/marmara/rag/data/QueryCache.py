import json
import os

class QueryCache:
    """
    Sorgu sonuclarini onbellege alarak sistem performansini artirir.
    Iteration 2 kapsaminda QueryCache gereksinimini karsilar.
    """
    def __init__(self, cache_file: object = "metadata/query_cache.json") -> object:

        self.cache_file: object = cache_file
        self.cache=self._load_cache()

    def _load_cache(self) -> object:

        if os.path.exists(self.cache_file):
            try:
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return {}
        return {}

    def get_answer(self, question: str) -> object:

        # Kucuk/buyuk harf duyarliligini ortadan kaldirarak kontrol et
        key=question.lower().strip()
        return self.cache.get(key)

    def put_answer(self, question: str, answer: str) -> object:

        key=question.lower().strip()
        self.cache[key] = answer
        self._save_cache()

    def _save_cache(self) -> object:

        # Dizin yoksa olustur
        os.makedirs(os.path.dirname(self.cache_file), exist_ok=True)
        with open(self.cache_file, 'w', encoding='utf-8') as f:
            json.dump(self.cache, f, ensure_ascii=False, indent=4)