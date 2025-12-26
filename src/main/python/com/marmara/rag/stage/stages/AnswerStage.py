# src/rag/stage/AnswerStage.py

from typing import Any
from com.marmara.rag.stage.Pipeline import IPipelineStage
from com.marmara.rag.stage import RagContext
from com.marmara.rag.pipeline.interfaces.IAnswerAgent import IAnswerAgent


class AnswerStage(IPipelineStage):

    def __init__(self, answer_agent: IAnswerAgent) -> object:

        self.answer_agent: IAnswerAgent = answer_agent

    def get_name(self) -> str:
        return "Answer"

    def execute(self, context: RagContext) -> None:
        self.answer_agent.answer(context)
