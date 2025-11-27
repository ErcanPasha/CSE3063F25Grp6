import json
import os
from collections import defaultdict

# Model paketinden Chunk sınıfını ve IndexEntry'yi import ediyoruz
from com.marmara.rag.model import Chunk

class IndexEntry:
    def __init__(self, doc_id=None, chunk_id=0, count=0):
        self.doc_id = doc_id
        self.chunk_id = chunk_id
        self.count = count

    def to_dict(self):
        return {
            "docId": self.doc_id,
            "chunkId": self.chunk_id,
            "count": self.count
        }

class KeywordIndex:
    def __init__(self):
        self.index = {} 

    def add_entry(self, term, entry):
        if term not in self.index:
            self.index[term] = []
        self.index[term].append(entry)

    def get_entries(self, term):
        return self.index.get(term, [])

    @classmethod
    def from_json(cls, path):
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            instance = cls()
            for term, entries_data in data.items():
                entries_list = []
                for entry_dict in entries_data:
                    entries_list.append(IndexEntry(
                        doc_id=entry_dict.get("docId"),
                        chunk_id=entry_dict.get("chunkId", 0),
                        count=entry_dict.get("count", 0)
                    ))
                instance.index[term] = entries_list
            return instance
        except Exception as e:
            raise RuntimeError(f"KeywordIndex JSON yuklenemedi: {path}") from e

class JsonChunkStore:
    def __init__(self):
        self.chunk_map = {}
        self.chunks_by_doc = defaultdict(list)

    def add_chunk(self, chunk):
        self.chunks_by_doc[chunk.doc_id].append(chunk)
        key = f"{chunk.doc_id}_{chunk.chunk_id}"
        self.chunk_map[key] = chunk

    def get_chunk(self, doc_id, chunk_id):
        return self.chunk_map.get(f"{doc_id}_{chunk_id}")
    
    def get_all_chunks(self):
        return list(self.chunk_map.values())

    @classmethod
    def from_json(cls, path):
        if not path:
            raise ValueError("JsonChunkStore path bos olamaz")

        try:
            # Chunk sınıfının com.marmara.rag.model paketinden geldiğinden emin olun
            from com.marmara.rag.model import Chunk
            
            with open(path, 'r', encoding='utf-8') as f:
                chunk_data_list = json.load(f)

            store = cls()
            for data in chunk_data_list:
                # --- DÜZELTME BAŞLANGICI ---
                # Chunk nesnesi oluşturulurken parametreler direkt verilmeli
                doc_id = data.get("docId")
                chunk_id = data.get("chunkId")
                text = data.get("text")
                metadata = data.get("metadata") # Opsiyonel
                
                # Constructor çağrısı:
                c = Chunk(doc_id=doc_id, chunk_id=chunk_id, text=text, metadata=metadata)
                # --- DÜZELTME BİTİŞİ ---

                store.add_chunk(c)
            
            return store

        except Exception as e:
            raise RuntimeError(f"JsonChunkStore yuklenemedi: {path}") from e