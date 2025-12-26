# src/rag/trace/TraceBus.py

from typing import List
from .ITraceSink import ITraceSink


class TraceBus:
    """
    Simple event dispatcher that forwards TraceEvents to sinks.
    """

    def __init__(self) -> object:

        self.sinks: List[ITraceSink] = []

    def add_sink(self, sink: ITraceSink) -> None:
        self.sinks.append(sink)

    def publish(self, event) -> None:
        for sink in self.sinks:
            sink.publish(event)
