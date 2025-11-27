from com.marmara.rag.stage.Pipeline import IPipelineStage

class RetrievalStage(IPipelineStage):
    def __init__(self, retriever):
        self.retriever = retriever

    def get_name(self):
        return "Retrieval"

    def execute(self, context):
        self.retriever.retrieve(context)