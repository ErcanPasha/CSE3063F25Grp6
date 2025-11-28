# src/rag/trace/JsonlTraceSink.py

import json
import os
from typing import Any

from .ITraceSink import ITraceSink


class JsonlTraceSink(ITraceSink):
    """
    Writes trace events to a .jsonl file (one JSON object per line).
    """

    def __init__(self, path: str):
        self.path: str = path

        try:
            directory = os.path.dirname(path)
            if directory and not os.path.exists(directory):
                os.makedirs(directory)

            # 'a' = append mode
            self.file = open(path, 'a', encoding='utf-8', buffering=1)

        except Exception as e:
            raise RuntimeError(f"Could not open trace file: {path}") from e

    def publish(self, event: Any) -> None:
        """
        Writes a TraceEvent as a JSON line.
        """
        try:
            json_str = json.dumps(event.to_dict(), ensure_ascii=False)
            self.file.write(json_str + '\n')
            self.file.flush()

        except Exception:
            # Trace failure must NOT break pipeline
            pass

    def __del__(self):
        try:
            if hasattr(self, "file") and not self.file.closed:
                self.file.close()
        except Exception:
            pass
