from com.marmara.rag.stage.Pipeline import IPipelineStage

class IntentDetectionStage(IPipelineStage):
    def __init__(self, detector):
        self.detector = detector

    def get_name(self):
        return "IntentDetection"

    def execute(self, context):
        if hasattr(context, 'question'):
            context.intent = self.detector.detect(context.question)