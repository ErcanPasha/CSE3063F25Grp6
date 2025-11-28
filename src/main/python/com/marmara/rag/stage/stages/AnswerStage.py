# src/rag/stage/AnswerStage.py

from typing import Any
from rag.stage.pipeline import IPipelineStage
from rag.stage.rag_context import RagContext
from rag.pipeline.interfaces.IAnswerAgent import IAnswerAgent


class AnswerStage(IPipelineStage):

    def __init__(self, answer_agent: IAnswerAgent):
        self.answer_agent: IAnswerAgent = answer_agent

    def get_name(self) -> str:
        return "Answer"

    def execute(self, context: RagContext) -> None:
        self.answer_agent.answer(context)
