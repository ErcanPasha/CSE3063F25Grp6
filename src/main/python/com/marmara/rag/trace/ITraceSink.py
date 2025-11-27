from abc import ABC, abstractmethod

class ITraceSink(ABC):
    @abstractmethod
    def publish(self, event):
        pass