from com.marmara.rag.stage.Pipeline import IPipelineStage

class QueryWritingStage(IPipelineStage):
    def __init__(self, writer):
        self.writer = writer

    def get_name(self):
        return "QueryWriting"

    def execute(self, context):
        if hasattr(context, 'question') and hasattr(context, 'intent'):
            context.query_terms = self.writer.write(context.question, context.intent)