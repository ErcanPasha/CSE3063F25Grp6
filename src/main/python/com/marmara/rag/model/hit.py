# src/main/python/com/marmara/rag/model/hit.py

from dataclasses import dataclass

from com.marmara.rag.model.chunk import Chunk


@dataclass
class Hit:
    """
    Retrieval result containing a chunk and its score.
    """

    chunk: Chunk
    score: float
