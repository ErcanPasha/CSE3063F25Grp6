# src/rag/trace/TraceEvent.py

import time
from typing import Any, Optional


class TraceEvent:
    """
    Represents one pipeline stage execution log entry.
    """

    def __init__(self, stage: str, inputs: Any) -> object:

        self.stage: str = stage
        self.inputs: Any = inputs
        self.timestamp=int(time.time() * 1000)

        self.outputs: Optional[Any] = None
        self.duration_ms: int = 0
        self.error: Optional[str] = None

    # ------- Setters -------

    def set_outputs(self, outputs: Any) -> None:
        self.outputs: object = outputs

    def set_duration_ms(self, duration_ms: int) -> None:
        self.duration_ms: object = duration_ms

    def set_error(self, error: str) -> None:
        self.error: object = error

    # ------- Getters (Java uyumlu) -------

    def get_stage(self) -> str:
        return self.stage

    def get_timestamp(self) -> int:
        return self.timestamp

    def get_inputs(self) -> Any:
        return self.inputs

    def get_outputs(self) -> Optional[Any]:
        return self.outputs

    def get_duration_ms(self) -> int:
        return self.duration_ms

    def get_error(self) -> Optional[str]:
        return self.error

    # ------- Serialization -------

    def to_dict(self) -> dict:
        return {
            "stage": self.stage,
            "timestamp": self.timestamp,
            "inputs": self.inputs,
            "outputs": self.outputs,
            "durationMs": self.duration_ms,
            "error": self.error,
        }
