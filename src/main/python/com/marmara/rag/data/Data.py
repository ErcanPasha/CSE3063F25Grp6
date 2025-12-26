# src/rag/data/data.py

import json
import os
import math
from collections import defaultdict
from typing import Dict, List, Optional, Any, Tuple

from com.marmara.rag.model.chunk import Chunk

# --- KEYWORD INDEX SINIFLARI ---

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


# JsonChunkStore ve IndexEntry aynı kalabilir.
# KeywordIndex sınıfını aşağıdakiyle güncelle:

class KeywordIndex:
    """
    A simple in-memory inverted index that maps keywords -> list[IndexEntry].
    """

    def __init__(self, path: Optional[str] = None):
        self.index: Dict[str, List[IndexEntry]] = {}
        self.path: object = path

    def add_entry(self, term: str, entry: IndexEntry) -> None:
        if term not in self.index:
            self.index[term] = []
        self.index[term].append(entry)

    def get_entries(self, term: str) -> List[IndexEntry]:
        return self.index.get(term, [])

    def save(self) -> None:
        """İndeksi JSON olarak kaydeder."""
        if not self.path:
            raise ValueError("Kayıt yolu (path) belirtilmedi!")
        
        # DÜZELTME: entries değişkeni burada doğru kullanılıyor
        output: object = {
            term: [
                {"docId": e.doc_id, "chunkId": e.chunk_id, "count": e.count} 
                for e in entries_list
            ] 
            for term, entries_list in self.index.items()
        }
        
        # Klasör yoksa oluştur
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(output, f, ensure_ascii=False, indent=2)

    @classmethod
    def from_json(cls, path: str) -> "KeywordIndex":
        try:
            with open(path, "r", encoding="utf-8") as f:
                data: Dict[str, Any] = json.load(f)

            instance=cls()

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
        
    def save(self) -> None:
            """İndeksi JSON olarak kaydeder."""
            if not self.path:
                raise ValueError("Kayıt yolu belirtilmedi!")
            
            # IndexEntry nesnelerini dict formatına çevirerek kaydet
            output: object = {
                term: [
                    {"docId": e.doc_id, "chunkId": e.chunk_id, "count": e.count} 
                    for e in entries
                ] 
                for term, entries in self.index.items()
            }
            
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(output, f, ensure_ascii=False, indent=2)        


# ... (Önceki importlar ve KeywordIndex sınıfı aynı kalabilir) ...

class JsonChunkStore:
    """
    Loads and stores Chunk objects from a JSON file.
    Provides fast lookup by (doc_id, chunk_id).
    """

    def __init__(self) -> object:

        self.chunk_map: Dict[str, Chunk] = {}
        self.chunks_by_doc: Dict[str, List[Chunk]] = defaultdict(list)

    def add_chunk(self, chunk: Chunk) -> None:
        self.chunks_by_doc[chunk.doc_id].append(chunk)
        key: str = f"{chunk.doc_id}_{chunk.chunk_id}"
        self.chunk_map[key] = chunk

    def get_chunk_by_id(self, unique_id: str) -> Optional[Chunk]:
        return self.chunk_map.get(unique_id)
    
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

            store=cls()

            for data in chunk_data_list:
                # JSON -> Python Chunk
                doc_id=data.get("docId")
                chunk_id=data.get("chunkId")
                text=data.get("text")
                metadata: Optional[Dict[str, Any]] = data.get("metadata")
                
                # YENİ: Intent Tags Okuma
                intent_tags=data.get("intent_tags", [])

                chunk=Chunk(
                    doc_id=doc_id,
                    chunk_id=chunk_id,
                    text=text,
                    metadata=metadata,
                    intent_tags=intent_tags
                )

                store.add_chunk(chunk)

            return store

        except Exception as e:
            raise RuntimeError(f"JsonChunkStore yüklenemedi: {path}") from e

# UnifiedIndex.py (Sadece ID ve Vektör)
import json
import os
from typing import Dict, List, Any

class UnifiedIndex:
    """
    Tüm arama verilerini (Vector + Keyword) tek bir dosyada tutan yönetici.
    """
    
    # --- HATAYI ÇÖZEN KISIM BURASI ---
    # Parantez içine 'index_file' parametresini ekliyoruz.
    def __init__(self, index_file: object = "data/unified_index.json") -> object:

        self.index_file: object = index_file
        # ---------------------------------
        
        # Veri Alanları
        self.idf_map: Dict[str, float] = {}
        self.vectors: Dict[str, Dict[str, float]] = {} 
        self.inverted_index: Dict[str, Dict[str, int]] = {}
        self.is_loaded: bool = False

    def load(self) -> object:

        """Diskteki dosyayı hafızaya yükler."""
        if self.is_loaded:
            return
        
        # Dosya yoksa veya yol yanlışsa bile çökmemesi için kontrol
        if os.path.exists(self.index_file):
            print(f"Unified Index yükleniyor: {self.index_file}...")
            try:
                with open(self.index_file, 'r', encoding='utf-8') as f:
                    data=json.load(f)
                    self.idf_map=data.get("idf_map", {})
                    self.vectors=data.get("vectors", {})
                    self.inverted_index=data.get("inverted_index", {})
            except Exception as e:
                print(f"[WARN] İndeks dosyası bozuk veya okunamadı: {e}")
        else:
            print(f"[INFO] İndeks dosyası bulunamadı, yeni oluşturulacak: {self.index_file}")
        
        self.is_loaded: bool = True

    def save(self) -> object:

        """Hafızadaki veriyi diske kaydeder."""
        # Klasör yoksa oluştur (FileNotFoundError almamak için)
        os.makedirs(os.path.dirname(self.index_file), exist_ok=True)
        
        data: object = {
            "idf_map": self.idf_map,
            "vectors": self.vectors,
            "inverted_index": self.inverted_index
        }
        print(f"Unified Index kaydediliyor: {self.index_file}")
        with open(self.index_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False)

    # --- Yardımcı Metodlar (Getter/Setter) ---
    def add_keyword_entry(self, term: str, key: str, count: int) -> object:

        if term not in self.inverted_index:
            self.inverted_index[term] = {}
        self.inverted_index[term][key] = count

    def get_keyword_postings(self, term: str) -> Dict[str, int]:
        return self.inverted_index.get(term, {})

    def set_idf_map(self, idf_map: Dict[str, float]):
        self.idf_map: object = idf_map

    def get_idf_map(self) -> Dict[str, float]:
        return self.idf_map

    def add_vector(self, doc_id: str, vector: Dict[str, float]):
        self.vectors[doc_id] = vector

    def has_vector(self, unique_id: str) -> bool:
        """
        Belirtilen ID'ye sahip vektörün index'te olup olmadığını kontrol eder.
        """
        return unique_id in self.vectors    