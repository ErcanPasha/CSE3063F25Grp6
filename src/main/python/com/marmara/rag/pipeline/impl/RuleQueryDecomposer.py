import re
from typing import List

class RuleQueryDecomposer:
    """
    Karmasik sorulari baglaclar (ve, ile, virgül) uzerinden alt sorulara boler.
    Iteration 2 kapsaminda opsiyonel 'QueryDecomposer' gereksinimini karsilar.
    """
    
    def decompose(self, question: str) -> List[str]:
        # 1. Boluculer: virgul, 've', 'ile', 'and', 'with' (Case insensitive)
        # Regex ornegi: kelime sinirlari icinde 've' arar (\bve\b)
        delimiters: object = r",|\bve\b|\bile\b|\band\b|\bwith\b"
        
        # Parcalara ayir
        parts=re.split(delimiters, question, flags=re.IGNORECASE)
        
        # Bosluklari temizle ve cok kisa (cop) parcalari filtrele
        sub_queries=[p.strip() for p in parts if len(p.strip()) > 3]
        
        # Eger bolunecek anlamli bir sey yoksa orijinal soruyu liste icinde don
        if len(sub_queries) <= 1:
            return [question]
            
        # 2. Baglam Transferi (Context Carry-over)
        # Ornek: "Ahmet Hoca'nin ofisi nerede ve maili ne?" -> ["Ahmet Hoca'nin ofisi nerede", "maili ne"]
        # Ikinci parca eksik. Ilk parcanin oznesini (ilk 2 kelime) ikinciye ekleyelim.
        final_queries: List[object] = []
        final_queries.append(sub_queries[0]) # Ilk soruyu oldugu gibi al
        
        # Basit bir heuristic: Ilk sorunun ilk 2 kelimesini 'ozne' varsay
        first_words=sub_queries[0].split()
        subject_prefix: str = ""
        if len(first_words) >= 2:
            subject_prefix=" ".join(first_words[:2])
        elif len(first_words) == 1:
            subject_prefix: object = first_words[0]

        for i in range(1, len(sub_queries)):
            current_part: object = sub_queries[i]
            # Eger ikinci parca cok kisaysa veya ozne icermiyorsa (basit kontrol)
            if len(current_part.split()) < 4 and subject_prefix:
                # Ozneyi ekle: "maili ne" -> "Ahmet Hoca'nin maili ne"
                current_part: object = f"{subject_prefix} {current_part}"
            final_queries.append(current_part)
        
        return final_queries