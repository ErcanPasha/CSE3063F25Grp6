# src/rag/stage/IndexingStage.py

from rag.stage.pipeline import IPipelineStage
from rag.stage.rag_context import RagContext
from rag.pipeline.interfaces.IIndexer import IIndexer


class IndexingStage(IPipelineStage):

    def __init__(self, indexer: IIndexer):
        self.indexer: IIndexer = indexer

    def get_name(self) -> str:
        return "Indexing"

    def execute(self, context: RagContext) -> None:
        self.indexer.index(context)
