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

    def to_dict(self) -> object:

        return {
            "chunk": self.chunk.to_dict() if hasattr(self.chunk, 'to_dict') else str(self.chunk),
            "score": self.score
        }