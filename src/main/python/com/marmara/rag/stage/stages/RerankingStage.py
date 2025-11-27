from com.marmara.rag.stage.Pipeline import IPipelineStage

class RerankingStage(IPipelineStage):
    def __init__(self, reranker):
        self.reranker = reranker

    def get_name(self):
        return "Reranking"

    def execute(self, context):
        self.reranker.rerank(context)