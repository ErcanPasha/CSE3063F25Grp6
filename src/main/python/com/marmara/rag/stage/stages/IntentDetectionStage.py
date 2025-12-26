# src/rag/stage/IntentDetectionStage.py

from com.marmara.rag.stage.Pipeline import IPipelineStage
from com.marmara.rag.stage import RagContext
from com.marmara.rag.pipeline.interfaces.IIntentDetector import IIntentDetector

class IntentDetectionStage(IPipelineStage):

    def __init__(self, detector: IIntentDetector) -> object:

        self.detector: IIntentDetector = detector

    def get_name(self) -> str:
        return "IntentDetection"

    def execute(self, context: RagContext) -> None:
        # Detector artık List[str] dönüyor
        tags=self.detector.detect(context.question)
        context.set_intent_tags(tags)