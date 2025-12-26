# src/rag/stage/RetrievalStage.py

from com.marmara.rag.stage.Pipeline import IPipelineStage
from com.marmara.rag.stage import RagContext
from com.marmara.rag.pipeline.interfaces.IRetriever import IRetriever


class RetrievalStage(IPipelineStage):

    def __init__(self, retriever: IRetriever) -> object:

        self.retriever: IRetriever = retriever

    def get_name(self) -> str:
        return "Retrieval"

    def execute(self, context: RagContext) -> None:
        self.retriever.retrieve(context)
