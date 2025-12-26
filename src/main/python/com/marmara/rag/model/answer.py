# src/main/python/com/marmara/rag/model/answer.py

from dataclasses import dataclass
from typing import List

from com.marmara.rag.model.hit import Hit


@dataclass
class Answer:
    """
    Final answer returned to the user.
    Contains the answer text and the retrieved hits used.
    """

    text: str
    supporting_hits: List[Hit]
