from abc import ABC, abstractmethod
from typing import List, Any

# Tip ipuçları (Type Hinting) için forward reference kullanıyoruz
# Gerçek kodda döngüsel import hatası almamak için string içinde belirtiyoruz ('RagContext' gibi)

class IIntentDetector(ABC):
    """
    Java: public interface IIntentDetector
    """
    
    @abstractmethod
    def detect(self, question: str):
        """
        Detect the intent of the given question.
        
        :param question: The user input question.
        :return: The detected Intent (Enum or String).
        """
        pass