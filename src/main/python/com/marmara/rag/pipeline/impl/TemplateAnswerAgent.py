import re
from typing import List
# DOĞRU IMPORT:
from com.marmara.rag.pipeline.interface import IAnswerAgent
from com.marmara.rag.model import Answer

class TemplateAnswerAgent(IAnswerAgent):

    def answer(self, context) -> None:
        # Java'da context.getRankedHits() -> Python'da context.ranked_hits
        reranked = getattr(context, 'ranked_hits', [])

        if not reranked:
            context.answer = Answer("No relevant information found.", [])
            print("[ANSWER] No hits -> fallback answer returned.")
            return

        top_hit = reranked[0]
        chunk_text = top_hit.chunk.text
        query_terms = getattr(context, 'query_terms', [])

        best_sentence = self._pick_best_sentence(chunk_text, query_terms)

        # Chunk start/end offset attribute'larının var olduğunu varsayıyoruz
        # Eğer yoksa 0-0 yazılabilir
        s_off = getattr(top_hit.chunk, 'start_offset', 0)
        e_off = getattr(top_hit.chunk, 'end_offset', 0)

        citation = (f"{top_hit.chunk.doc_id}:"
                    f"{top_hit.chunk.chunk_id}:"
                    f"{s_off}-"
                    f"{e_off}")

        final_text = f"Your answer: {best_sentence}\nSee: {citation}"
        context.answer = Answer(final_text, [citation])

        print("[ANSWER] Completed. Final answer generated.")

    def _pick_best_sentence(self, text: str, terms: List[str]) -> str:
        raw_sentences = re.split(r'[.!?]', text)
        sentences = [s.strip() for s in raw_sentences if s.strip()]

        if not sentences:
            return ""

        best = sentences[0]
        best_score = 0

        for s in sentences:
            score = 0
            s_lower = s.lower()
            for term in terms:
                if term.lower() in s_lower:
                    score += 1
            
            if score > best_score:
                best_score = score
                best = s

        return best