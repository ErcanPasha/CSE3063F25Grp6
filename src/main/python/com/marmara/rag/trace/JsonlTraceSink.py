# src/rag/trace/JsonlTraceSink.py

import json
import os
from typing import Any

from .ITraceSink import ITraceSink


class JsonlTraceSink(ITraceSink):
    """
    Writes trace events to a .jsonl file (one JSON object per line).
    """

    def __init__(self, path: str) -> object:

        self.path: str = path

        try:
            directory=os.path.dirname(path)
            if directory and not os.path.exists(directory):
                os.makedirs(directory)

            # 'a' = append mode
            self.file=open(path, 'a', encoding='utf-8', buffering=1)

        except Exception as e:
            raise RuntimeError(f"Could not open trace file: {path}") from e

    def publish(self, event: Any) -> None:
        try:
            data=event.to_dict()
            json_str=json.dumps(data, ensure_ascii=False)
            self.file.write(json_str + '\n')
            self.file.flush()
        except Exception as e:
            # Pass yerine hatayı yazdır ki neden log gelmediğini görelim
            print(f"[ERROR] Trace logging failed: {e}")

    def __del__(self) -> object:

        try:
            if hasattr(self, "file") and not self.file.closed:
                self.file.close()
        except Exception:
            pass
