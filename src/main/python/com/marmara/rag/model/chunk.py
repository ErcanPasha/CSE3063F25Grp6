# src/main/python/com/marmara/rag/model/chunk.py

from dataclasses import dataclass
from typing import Dict, Any, Optional


@dataclass
class Chunk:
    """
    A single document chunk loaded from the chunk store.
    """

    doc_id: str
    chunk_id: int
    text: str
    metadata: Optional[Dict[str, Any]] = None
