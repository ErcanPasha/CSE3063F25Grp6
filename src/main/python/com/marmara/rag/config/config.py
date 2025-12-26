import json
import yaml
import os
from typing import Dict, Set, Optional, Any
from dataclasses import dataclass

@dataclass
class RagConfig:
    intent_detector: Optional["RagConfig.IntentDetectorConfig"] = None
    query_writer: Optional["RagConfig.QueryWriterConfig"] = None
    retriever: Optional["RagConfig.RetrieverConfig"] = None
    reranker: Optional["RagConfig.RerankerConfig"] = None
    answer_agent: Optional["RagConfig.AnswerAgentConfig"] = None
    indexer: Optional["RagConfig.IndexerConfig"] = None

    @dataclass
    class IntentDetectorConfig:
        type: Optional[str] = None
        rules_file: Optional[str] = None

        def __init__(self, data: Optional[Dict[str, Any]] = None):
            if data:
                self.type=data.get("type")
                self.rules_file=data.get("rulesFile")

    @dataclass
    class QueryWriterConfig:
        type: Optional[str] = None
        stopwords: Optional[str] = None
        max_terms: int = 10

        def __init__(self, data: Optional[Dict[str, Any]] = None):
            if data:
                self.type=data.get("type")
                self.stopwords=data.get("stopwords")
                self.max_terms=data.get("maxTerms", 10)

    @dataclass
    class RetrieverConfig:
        type: Optional[str] = None
        index_path: Optional[str] = None
        chunk_store_path: Optional[str] = None
        top_k: int = 10
        tag_weight: float = 2.0  # YENİ: Tag ağırlığı

        def __init__(self, data: Optional[Dict[str, Any]] = None):
            if data:
                self.type=data.get("type")
                self.index_path=data.get("indexPath")
                self.chunk_store_path=data.get("chunkStorePath")
                self.top_k=data.get("topK", 10)
                self.tag_weight=data.get("tagWeight", 2.0)

    @dataclass
    class RerankerConfig:
        type: Optional[str] = None
        window: int = 15

        def __init__(self, data: Optional[Dict[str, Any]] = None):
            if data:
                self.type=data.get("type")
                self.window=data.get("window", 15)

    @dataclass
    class AnswerAgentConfig:
        type: Optional[str] = None
        template_path: Optional[str] = None

        def __init__(self, data: Optional[Dict[str, Any]] = None):
            if data:
                self.type=data.get("type")
                self.template_path=data.get("templatePath")

    class IndexerConfig:
        chunkStorePath: Optional[str] = None
        vectorIndexPath: Optional[str] = None
        keywordIndexPath: Optional[str] = None

        def __init__(self, data: Optional[Dict[str, Any]] = None):
            if data:
                self.chunkStorePath=data.get("chunkStorePath")
                self.vectorIndexPath=data.get("vectorIndexPath")
                self.keywordIndexPath=data.get("keywordIndexPath")


class ConfigLoader:
    @staticmethod
    def load(path: str) -> RagConfig:
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data: Dict[str, Any] = yaml.safe_load(f)

            config=RagConfig()

            if "intentDetector" in data:
                config.intent_detector = RagConfig.IntentDetectorConfig(data["intentDetector"])

            if "queryWriter" in data:
                config.query_writer = RagConfig.QueryWriterConfig(data["queryWriter"])

            if "retriever" in data:
                config.retriever = RagConfig.RetrieverConfig(data["retriever"])

            if "reranker" in data:
                config.reranker = RagConfig.RerankerConfig(data["reranker"])

            if "answerAgent" in data:
                config.answer_agent = RagConfig.AnswerAgentConfig(data["answerAgent"])

            if "indexer" in data:
                config.indexer = RagConfig.IndexerConfig(data["indexer"])

            return config

        except Exception as e:
            raise RuntimeError(f"Config dosyası yüklenemedi: {path}") from e


class ConfigDataLoader:
    @staticmethod
    def load_stopwords(path: Optional[str]) -> Set[str]:
        result=set()

        if not path:
            return result

        try:
            with open(path, 'r', encoding='utf-8') as f:
                root: Dict[str, Any] = json.load(f)

            arr=root.get("stopwords")
            if isinstance(arr, list):
                for node in arr:
                    if isinstance(node, str):
                        result.add(node.lower())

            return result

        except Exception as e:
            raise RuntimeError(f"Stopwords JSON okunamadı: {path}") from e