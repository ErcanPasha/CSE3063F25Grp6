from dataclasses import dataclass, field
from typing import Dict, Any, Optional, List

@dataclass
class Chunk:
    """
    A single document chunk loaded from the chunk store.
    Updated to include intent_tags.
    """

    doc_id: str
    chunk_id: int
    text: str
    metadata: Optional[Dict[str, Any]] = None
    intent_tags: List[str] = field(default_factory=list)  # YENİ ALAN

    def to_dict(self) -> object:

        return {
            "docId": self.doc_id,
            "chunkId": self.chunk_id,
            "text": self.text,
            "metadata": self.metadata,
            "intent_tags": self.intent_tags # JSON çıktısında görünsün
        }   