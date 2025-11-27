from abc import ABC, abstractmethod
from typing import List, Any
class IAnswerAgent(ABC):
    """
    Java: public interface IAnswerAgent
    """

    @abstractmethod
    def answer(self, context) -> None:
        """
        Sıralanmış sonuçları kullanarak nihai cevabı üretir.
        
        :param context: Pipeline bağlamı (RagContext)
        """
        pass