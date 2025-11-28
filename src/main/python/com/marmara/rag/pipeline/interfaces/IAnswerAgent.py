# src/rag/pipeline/interfaces/IAnswerAgent.py

from abc import ABC, abstractmethod
from typing import Any
from rag.stage.rag_context import RagContext


class IAnswerAgent(ABC):
    """
    Interface for answer-generation components.
    """

    @abstractmethod
    def answer(self, context: RagContext) -> None:
        """
        Produce the final answer using ranked results in the context.
        """
        pass
