# src/rag/stage/QueryWritingStage.py

from rag.stage.pipeline import IPipelineStage
from rag.stage.rag_context import RagContext
from rag.pipeline.interfaces.IQueryWriter import IQueryWriter


class QueryWritingStage(IPipelineStage):

    def __init__(self, writer: IQueryWriter):
        self.writer: IQueryWriter = writer

    def get_name(self) -> str:
        return "QueryWriting"

    def execute(self, context: RagContext) -> None:
        context.query_terms = self.writer.write(context.question, context.intent)
