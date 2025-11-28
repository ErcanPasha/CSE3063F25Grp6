# src/rag/stage/QueryWritingStage.py

from com.marmara.rag.stage.Pipeline import IPipelineStage
from com.marmara.rag.stage import RagContext
from com.marmara.rag.pipeline.interfaces.IQueryWriter import IQueryWriter


class QueryWritingStage(IPipelineStage):

    def __init__(self, writer: IQueryWriter):
        self.writer: IQueryWriter = writer

    def get_name(self) -> str:
        return "QueryWriting"

    def execute(self, context: RagContext) -> None:
        context.query_terms = self.writer.write(context.question, context.intent)
