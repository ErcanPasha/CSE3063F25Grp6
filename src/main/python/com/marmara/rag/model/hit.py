# src/rag/model/hit.py

from dataclasses import dataclass
from .chunk import Chunk

@dataclass
class Hit:
    """
    Retrieval result containing a chunk and its score.
    """
    chunk: Chunk
    score: float
