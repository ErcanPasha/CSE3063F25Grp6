# src/rag/stage/RerankingStage.py

from com.marmara.rag.stage.Pipeline import IPipelineStage
from com.marmara.rag.stage import RagContext
from com.marmara.rag.pipeline.interfaces import IReranker


class RerankingStage(IPipelineStage):

    def __init__(self, reranker: IReranker) -> object:

        self.reranker: IReranker = reranker

    def get_name(self) -> str:
        return "Reranking"

    def execute(self, context: RagContext) -> None:
        self.reranker.rerank(context)
