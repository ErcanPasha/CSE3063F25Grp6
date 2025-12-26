from typing import Optional, List
from com.marmara.rag.stage.Pipeline import Pipeline
from com.marmara.rag.stage.RagContext import RagContext
from com.marmara.rag.data.QueryCache import QueryCache
# Yeni import (Opsiyonel tip belirtimi icin)
# from com.marmara.rag.pipeline.impl.RuleQueryDecomposer import RuleQueryDecomposer

class RagOrchestrator:
    """
    Orchestrates the full RAG pipeline with QueryCache and QueryDecomposer support.
    """

    def __init__(self, pipeline: Pipeline, cache: Optional[QueryCache] = None, decomposer = None):
        self.pipeline: Pipeline = pipeline
        self.cache: Optional[QueryCache] = cache
        self.decomposer: object = decomposer # RuleQueryDecomposer nesnesi

    def run(self, question: str) -> Optional[str]:
        """
        Executes the pipeline. Handles caching and query decomposition loops.
        """
        # 1. Onbellek kontrolü
        if self.cache:
            cached_answer=self.cache.get_answer(question)
            if cached_answer:
                print(f"[CACHE] Sonuc onbellekten getirildi.")
                return cached_answer

        # 2. Decomposer Kontrolu (Soru Parçalama)
        sub_questions: List[object] = [question]
        if self.decomposer:
            # Soruyu alt bilesenlerine ayir
            sub_questions=self.decomposer.decompose(question)
            if len(sub_questions) > 1:
                print(f"[ORCHESTRATOR] Soru {len(sub_questions)} parcaya bolundu: {sub_questions}")

        # 3. Pipeline Calistirma (Dongu)
        final_answers: List[object] = []
        
        for sub_q in sub_questions:
            context=RagContext(sub_q)
            self.pipeline.execute(context)
            
            ans=context.get_answer()
            if ans:
                final_answers.append(ans)

        # 4. Cevaplari Birlestirme (Merge)
        if not final_answers:
            full_response: Optional[object] = None
        elif len(final_answers) == 1:
            full_response: object = final_answers[0]
        else:
            # Birden fazla cevap varsa bunlari anlamli sekilde birlestir
            full_response: str = "Bu soru birden fazla kısımdan oluşmaktadır:\n"
            for idx, ans in enumerate(final_answers, 1):
                full_response += f"\n--- Kısım {idx} (Soru: {sub_questions[idx-1]}) ---\n{ans}\n"

        # 5. Sonucu onbellege kaydetme (Orijinal soru anahtariyla)
        if self.cache and full_response:
            self.cache.put_answer(question, full_response)

        return full_response