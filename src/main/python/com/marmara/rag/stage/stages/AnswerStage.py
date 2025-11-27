from com.marmara.rag.stage.Pipeline import IPipelineStage

class AnswerStage(IPipelineStage):
    def __init__(self, answer_agent):
        self.answer_agent = answer_agent

    def get_name(self):
        return "Answer"

    def execute(self, context):
        self.answer_agent.answer(context)