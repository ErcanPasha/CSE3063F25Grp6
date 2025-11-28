# src/rag/stage/RetrievalStage.py

from rag.stage.pipeline import IPipelineStage
from rag.stage.rag_context import RagContext
from rag.pipeline.interfaces.IRetriever import IRetriever


class RetrievalStage(IPipelineStage):

    def __init__(self, retriever: IRetriever):
        self.retriever: IRetriever = retriever

    def get_name(self) -> str:
        return "Retrieval"

    def execute(self, context: RagContext) -> None:
        self.retriever.retrieve(context)
