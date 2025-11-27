from abc import ABC, abstractmethod

class IPipelineStage(ABC):
    @abstractmethod
    def execute(self, context):
        """
        Her stage bu metodu implemente etmeli.
        """
        pass

    @abstractmethod
    def get_name(self):
        """
        Stage ismini döndürür (Loglama ve Trace için).
        """
        pass

class Pipeline:
    def __init__(self, stages, trace_bus=None):
        self.stages = stages
        self.trace_bus = trace_bus

    def execute(self, context):
        for stage in self.stages:
            try:
                # Loglama örneği
                # print(f"Executing Stage: {stage.get_name()}")
                
                # process yerine execute kullanıyoruz
                stage.execute(context)
                
            except Exception as e:
                print(f"[Pipeline Error] Stage failed: {stage.get_name()} -> {e}")
                break
        return context