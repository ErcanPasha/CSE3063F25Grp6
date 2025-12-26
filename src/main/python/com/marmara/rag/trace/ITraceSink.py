# src/rag/trace/ITraceSink.py

from abc import ABC, abstractmethod
from typing import Protocol, Any


class ITraceSink(ABC):
    """
    Interface for trace sinks (file, console, network, etc.)
    """

    @abstractmethod
    def publish(self, event: Any) -> None:
        pass
