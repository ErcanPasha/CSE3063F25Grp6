import re
from typing import List
from rag.pipeline.interface import IAnswerAgent
from rag.model.answer import Answer
# Hit ve Chunk sınıflarının import edildiğini varsayıyoruz, ama tip kontrolü için gerekli değilse yazmayabiliriz.

class TemplateAnswerAgent(IAnswerAgent):
    """
    Java'daki TemplateAnswerAgent sınıfının Python portu.
    En iyi chunk'ı alır, içinden en iyi cümleyi seçer ve şablon bir cevap oluşturur.
    """

    def answer(self, context) -> None:
        # Java: context.getRankedHits()
        reranked = context.ranked_hits

        # Eğer sonuç yoksa fallback (yedek) cevap dön
        if not reranked:
            context.answer = Answer("No relevant information found.", [])
            print("[ANSWER] No hits -> fallback answer returned.")
            return

        # Top-1 hit (Listenin başındaki en iyi sonuç)
        top_hit = reranked[0]
        
        chunk_text = top_hit.chunk.text
        query_terms = context.query_terms

        # En iyi cümleyi deterministik olarak seç
        best_sentence = self._pick_best_sentence(chunk_text, query_terms)

        # Citation (Kaynakça) oluştur: docId:chunkId:start-end
        # Java'daki String concatenation yerine Python f-string kullanıyoruz (daha temiz)
        citation = (f"{top_hit.chunk.doc_id}:"
                    f"{top_hit.chunk.chunk_id}:"
                    f"{top_hit.chunk.start_offset}-"
                    f"{top_hit.chunk.end_offset}")

        # Final cevabı oluştur
        final_text = f"Your answer: {best_sentence}\nSee: {citation}"

        # Cevabı context'e yaz
        # Java: new Answer(finalText, List.of(citation))
        context.answer = Answer(final_text, [citation])

        print("[ANSWER] Completed. Final answer generated.")

    # ------------------------------------------------------------
    # HELPER — BEST SENTENCE SELECTION
    # ------------------------------------------------------------
    def _pick_best_sentence(self, text: str, terms: List[str]) -> str:
        """
        Metni cümlelere böler ve içinde sorgu terimleri en çok geçen cümleyi seçer.
        """
        # Java: text.split("[.!?]") -> Regex ile bölme
        # Python'da re.split kullanıyoruz.
        # Nokta, ünlem veya soru işaretine göre böl.
        raw_sentences = re.split(r'[.!?]', text)

        # Boşlukları temizle ve boş stringleri ele (Java'nın split'i bazen boşluk bırakabilir)
        sentences = [s.strip() for s in raw_sentences if s.strip()]

        if not sentences:
            return ""

        best = sentences[0]
        best_score = 0

        for s in sentences:
            # Puanlama
            score = 0
            s_lower = s.lower()
            
            for term in terms:
                # Java: contains -> Python: in
                if term.lower() in s_lower:
                    score += 1
            
            # Daha iyi bir skor varsa güncelle
            if score > best_score:
                best_score = score
                best = s

        return best