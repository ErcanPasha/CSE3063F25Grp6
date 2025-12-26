# src/rag/stage/IndexingStage.py

from com.marmara.rag.stage.Pipeline import IPipelineStage
from com.marmara.rag.stage import RagContext
from com.marmara.rag.data.IIndexer import IIndexer


class IndexingStage(IPipelineStage):

    def __init__(self, indexer: IIndexer) -> object:

        self.indexer: IIndexer = indexer

    def get_name(self) -> str:
        return "Indexing"

    def execute(self, context: RagContext) -> None:
        self.indexer.index(context)
