# src/rag/stage/IndexingStage.py

from com.marmara.rag.stage.Pipeline import IPipelineStage
from com.marmara.rag.stage import RagContext
from com.marmara.rag.pipeline.interfaces.IIndexer import IIndexer


class IndexingStage(IPipelineStage):

    def __init__(self, indexer: IIndexer):
        self.indexer: IIndexer = indexer

    def get_name(self) -> str:
        return "Indexing"

    def execute(self, context: RagContext) -> None:
        self.indexer.index(context)
