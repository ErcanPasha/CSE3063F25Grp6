from typing import Optional
from com.marmara.rag.stage.Pipeline import Pipeline
from com.marmara.rag.stage.RagContext import RagContext
from com.marmara.rag.data.QueryCache import QueryCache

class RagOrchestrator:
    """
    Orchestrates the full RAG pipeline.
    QueryDecomposer removed for simpler execution.
    """

    def __init__(self, pipeline: Pipeline, cache: Optional[QueryCache] = None):
        self.pipeline: Pipeline = pipeline
        self.cache: Optional[QueryCache] = cache
        # Decomposer parametresi ve değişkeni kaldırıldı.

    def run(self, question: str) -> Optional[str]:
        """
        Executes the pipeline for a single question.
        """
        # 1. Önbellek (Cache) Kontrolü
        if self.cache:
            cached_answer = self.cache.get_answer(question)
            if cached_answer:
                print(f"[CACHE] Sonuc onbellekten getirildi.")
                return cached_answer

        # 2. Pipeline Çalıştırma (Parçalama yok, tek sefer çalışır)
        print(f"[ORCHESTRATOR] Soru işleniyor: {question}")
        
        context = RagContext(question)
        self.pipeline.execute(context)
        
        # Cevabı al
        final_answer = context.get_answer()

        # 3. Sonucu Önbelleğe Kaydetme
        if self.cache and final_answer:
            self.cache.put_answer(question, final_answer)

        return final_answer