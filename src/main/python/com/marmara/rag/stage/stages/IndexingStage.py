from com.marmara.rag.stage.Pipeline import IPipelineStage

class IndexingStage(IPipelineStage):
    def __init__(self, indexer):
        self.indexer = indexer

    def get_name(self):
        return "Indexing"

    def execute(self, context):
        self.indexer.index(context)