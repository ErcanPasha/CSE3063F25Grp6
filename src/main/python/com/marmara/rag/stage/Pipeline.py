# src/rag/stage/pipeline.py

from abc import ABC, abstractmethod
from typing import List, Optional
from com.marmara.rag.stage import RagContext


class IPipelineStage(ABC):
    """
    Base interface for all pipeline stages.
    """

    @abstractmethod
    def execute(self, context: RagContext) -> None:
        pass

    @abstractmethod
    def get_name(self) -> str:
        pass


class Pipeline:
    """
    Executes pipeline stages in order and logs via TraceBus if available.
    """

    def __init__(self, stages: List[IPipelineStage], trace_bus: Optional[object] = None):
        self.stages: List[IPipelineStage] = stages
        self.trace_bus = trace_bus

    def execute(self, context: RagContext) -> RagContext:
        for stage in self.stages:
            try:
                stage.execute(context)
            except Exception as e:
                print(f"[Pipeline Error] Stage failed: {stage.get_name()} -> {e}")
                break

        return context
