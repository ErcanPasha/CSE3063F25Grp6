# src/rag/pipeline/interfaces/IAnswerAgent.py

from abc import ABC, abstractmethod
from typing import Any
from com.marmara.rag.stage import RagContext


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
