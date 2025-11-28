# src/rag/stage/RerankingStage.py

from rag.stage.pipeline import IPipelineStage
from rag.stage.rag_context import RagContext
from rag.pipeline.interfaces.IReranker import IReranker


class RerankingStage(IPipelineStage):

    def __init__(self, reranker: IReranker):
        self.reranker: IReranker = reranker

    def get_name(self) -> str:
        return "Reranking"

    def execute(self, context: RagContext) -> None:
        self.reranker.rerank(context)
