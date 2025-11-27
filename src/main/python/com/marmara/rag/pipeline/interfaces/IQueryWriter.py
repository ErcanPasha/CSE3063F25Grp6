from abc import ABC, abstractmethod
from typing import List, Any

class IQueryWriter(ABC):
    """
    Java: public interface IQueryWriter
    """

    @abstractmethod
    def write(self, question: str, intent) -> List[str]:
        """
        Converts a user question into a list of query terms for retrieval.

        :param question: The user input question.
        :param intent: The detected intent (can be used to apply boosters).
        :return: A list of search terms (List[str]).
        """
        pass