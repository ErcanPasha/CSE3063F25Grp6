from com.marmara.rag.stage import Pipeline
from com.marmara.rag.stage import RagContext 

class RagOrchestrator:

    # Dependency Injection: Pipeline dışarıda hazırlanıp buraya verilir.
    def __init__(self, pipeline):
        self.pipeline = pipeline

    def run(self, question):
        # RagContext oluşturulur
        context = RagContext(question)
        
        # Pipeline çalıştırılır
        self.pipeline.execute(context)
        
        # Cevap döndürülür
        return context.get_answer()