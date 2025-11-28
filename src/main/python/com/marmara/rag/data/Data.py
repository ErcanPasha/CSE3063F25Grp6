# src/rag/data/data.py

import json
import os
from collections import defaultdict
from typing import Dict, List, Optional, Any

from com.marmara.rag.model.chunk import Chunk


class IndexEntry:
    """
    Python version of IndexEntry with type hints.
    Represents a single inverted index entry.
    """

    def __init__(self, doc_id: Optional[str] = None, chunk_id: int = 0, count: int = 0):
        self.doc_id: Optional[str] = doc_id
        self.chunk_id: int = chunk_id
        self.count: int = count

    def to_dict(self) -> Dict[str, Any]:
        return {
            "docId": self.doc_id,
            "chunkId": self.chunk_id,
            "count": self.count
        }


class KeywordIndex:
    """
    A simple in-memory inverted index that maps keywords → list[IndexEntry].
    """

    def __init__(self):
        self.index: Dict[str, List[IndexEntry]] = {}

    def add_entry(self, term: str, entry: IndexEntry) -> None:
        if term not in self.index:
            self.index[term] = []
        self.index[term].append(entry)

    def get_entries(self, term: str) -> List[IndexEntry]:
        return self.index.get(term, [])

    @classmethod
    def from_json(cls, path: str) -> "KeywordIndex":
        try:
            with open(path, "r", encoding="utf-8") as f:
                data: Dict[str, Any] = json.load(f)

            instance = cls()

            for term, entries_data in data.items():
                entries_list: List[IndexEntry] = []

                for entry_dict in entries_data:
                    entries_list.append(
                        IndexEntry(
                            doc_id=entry_dict.get("docId"),
                            chunk_id=entry_dict.get("chunkId", 0),
                            count=entry_dict.get("count", 0)
                        )
                    )

                instance.index[term] = entries_list

            return instance

        except Exception as e:
            raise RuntimeError(f"KeywordIndex JSON yüklenemedi: {path}") from e


class JsonChunkStore:
    """
    Loads and stores Chunk objects from a JSON file.
    Provides fast lookup by (doc_id, chunk_id).
    """

    def __init__(self):
        self.chunk_map: Dict[str, Chunk] = {}
        self.chunks_by_doc: Dict[str, List[Chunk]] = defaultdict(list)

    def add_chunk(self, chunk: Chunk) -> None:
        self.chunks_by_doc[chunk.doc_id].append(chunk)
        key: str = f"{chunk.doc_id}_{chunk.chunk_id}"
        self.chunk_map[key] = chunk

    def get_chunk(self, doc_id: str, chunk_id: int) -> Optional[Chunk]:
        return self.chunk_map.get(f"{doc_id}_{chunk_id}")

    def get_all_chunks(self) -> List[Chunk]:
        return list(self.chunk_map.values())

    @classmethod
    def from_json(cls, path: str) -> "JsonChunkStore":
        if not path:
            raise ValueError("JsonChunkStore path boş olamaz")

        try:
            with open(path, "r", encoding="utf-8") as f:
                chunk_data_list: List[Dict[str, Any]] = json.load(f)

            store = cls()

            for data in chunk_data_list:
                # JSON → Python Chunk
                doc_id: str = data.get("docId")
                chunk_id: int = data.get("chunkId")
                text: str = data.get("text")
                metadata: Optional[Dict[str, Any]] = data.get("metadata")

                chunk = Chunk(
                    doc_id=doc_id,
                    chunk_id=chunk_id,
                    text=text,
                    metadata=metadata
                )

                store.add_chunk(chunk)

            return store

        except Exception as e:
            raise RuntimeError(f"JsonChunkStore yüklenemedi: {path}") from e
