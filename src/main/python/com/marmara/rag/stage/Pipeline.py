from abc import ABC, abstractmethod
import time
from typing import List, Optional
from com.marmara.rag.stage import RagContext
from com.marmara.rag.trace import TraceEvent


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
        self.trace_bus: object = trace_bus

    def execute(self, context: RagContext) -> None:
        for stage in self.stages:
            # Stage başlamadan önceki context durumunu kopyala
            inputs=self._capture_state(context)
            event=TraceEvent(stage.__class__.__name__, inputs)
            start_time=time.time()
            
            try:
                stage.execute(context)
                # Stage bittikten sonraki yeni durumu kopyala
                event.set_outputs(self._capture_state(context))
            except Exception as e:
                event.set_error(str(e))
                raise e
            finally:
                duration=int((time.time() - start_time) * 1000)
                event.set_duration_ms(duration)
                if self.trace_bus:
                    self.trace_bus.publish(event)

    def _capture_state(self, context: RagContext) -> dict:
        """Java'daki ObjectMapper'ın yaptığı işi manuel (ve güvenli) yapar."""
        return {
            "question": context.get_question(),
            # DÜZELTME: get_intent() yerine get_intent_tags() kullanıyoruz
            "intent_tags": context.get_intent_tags(), 
            "queryTerms": context.get_query_terms(),
            "termCount": len(context.get_query_terms()),
            "retrievedHits": [h.to_dict() for h in context.get_retrieved_hits()],
            "retrievedHitCount": len(context.get_retrieved_hits()),
            "rankedHits": [h.to_dict() for h in context.get_ranked_hits()],
            "rankedHitCount": len(context.get_ranked_hits())
        }