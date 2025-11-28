# src/rag/model/hit.py

from dataclasses import dataclass
from rag.model.chunk import Chunk


@dataclass
class Hit:
    """
    Retrieval result containing a chunk and its score.
    """

    chunk: Chunk
    score: float
