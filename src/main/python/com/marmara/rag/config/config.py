# src/rag/config/config.py

import json
import yaml
import os
from typing import Dict, Set, Optional, Any
from dataclasses import dataclass

# Yeni import (senin Python projesine uygun)
from  com.marmara.rag.model.intent import Intent


@dataclass
class RagConfig:
    intent_detector: Optional["RagConfig.IntentDetectorConfig"] = None
    query_writer: Optional["RagConfig.QueryWriterConfig"] = None
    retriever: Optional["RagConfig.RetrieverConfig"] = None
    reranker: Optional["RagConfig.RerankerConfig"] = None
    answer_agent: Optional["RagConfig.AnswerAgentConfig"] = None
    indexer : Optional["RagConfig.IndexerConfig"] = None

    @dataclass
    class IntentDetectorConfig:
        type: Optional[str] = None
        rules_file: Optional[str] = None

        def __init__(self, data: Optional[Dict[str, Any]] = None):
            if data:
                self.type = data.get("type")
                self.rules_file = data.get("rulesFile")

    @dataclass
    class QueryWriterConfig:
        type: Optional[str] = None
        stopwords: Optional[str] = None
        boosters: Optional[str] = None
        max_terms: int = 10

        def __init__(self, data: Optional[Dict[str, Any]] = None):
            if data:
                self.type = data.get("type")
                self.stopwords = data.get("stopwords")
                self.boosters = data.get("boosters")
                self.max_terms = data.get("maxTerms", 10)

    @dataclass
    class RetrieverConfig:
        type: Optional[str] = None
        index_path: Optional[str] = None
        chunk_store_path: Optional[str] = None
        top_k: int = 10

        def __init__(self, data: Optional[Dict[str, Any]] = None):
            if data:
                self.type = data.get("type")
                self.index_path = data.get("indexPath")
                self.chunk_store_path = data.get("chunkStorePath")
                self.top_k = data.get("topK", 10)

    @dataclass
    class RerankerConfig:
        type: Optional[str] = None
        window: int = 15

        def __init__(self, data: Optional[Dict[str, Any]] = None):
            if data:
                self.type = data.get("type")
                self.window = data.get("window", 15)

    @dataclass
    class AnswerAgentConfig:
        type: Optional[str] = None
        template_path: Optional[str] = None

        def __init__(self, data: Optional[Dict[str, Any]] = None):
            if data:
                self.type = data.get("type")
                self.template_path = data.get("templatePath")

    class IndexerConfig:
        chunkStorePath: Optional[str] = None
        vectorIndexPath: Optional[str] = None
        keywordIndexPath: Optional[str] = None

        def __init__(self, data: Optional[Dict[str, Any]] = None):
            if data:
                self.chunkStorePath = data.get("chunkStorePath")
                self.vectorIndexPath = data.get("vectorIndexPath")
                self.keywordIndexPath = data.get("keywordIndexPath")           


class ConfigLoader:
    @staticmethod
    def load(path: str) -> RagConfig:
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data: Dict[str, Any] = yaml.safe_load(f)

            config = RagConfig()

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
    def load_intent_rules(path: Optional[str]) -> Dict[Intent, Set[str]]:
        result: Dict[Intent, Set[str]] = {}

        if not path:
            return result

        try:
            with open(path, 'r', encoding='utf-8') as f:
                root: Dict[str, Any] = json.load(f)

            intents_node = root.get("intent_keywords")
            if isinstance(intents_node, dict):

                for intent_name, keywords_array in intents_node.items():
                    try:
                        intent_enum: Intent = Intent[intent_name]
                    except KeyError:
                        continue

                    keywords: Set[str] = set()

                    if isinstance(keywords_array, list):
                        for kw in keywords_array:
                            if isinstance(kw, str):
                                keywords.add(kw.lower())

                    result[intent_enum] = keywords

            return result

        except Exception as e:
            raise RuntimeError(f"Intent rules JSON okunamadı: {path}") from e

    @staticmethod
    def load_stopwords(path: Optional[str]) -> Set[str]:
        result: Set[str] = set()

        if not path:
            return result

        try:
            with open(path, 'r', encoding='utf-8') as f:
                root: Dict[str, Any] = json.load(f)

            arr = root.get("stopwords")
            if isinstance(arr, list):
                for node in arr:
                    if isinstance(node, str):
                        result.add(node.lower())

            return result

        except Exception as e:
            raise RuntimeError(f"Stopwords JSON okunamadı: {path}") from e

    @staticmethod
    def load_boosters(path: Optional[str]) -> Dict[Intent, Set[str]]:
        result: Dict[Intent, Set[str]] = {}

        if not path:
            return result

        try:
            with open(path, 'r', encoding='utf-8') as f:
                root: Dict[str, Any] = json.load(f)

            boosters_node = root.get("boosters")
            if isinstance(boosters_node, dict):
                for intent_name, boosters_array in boosters_node.items():
                    try:
                        intent_enum = Intent[intent_name]
                    except KeyError:
                        continue

                    boosters: Set[str] = set()

                    if isinstance(boosters_array, list):
                        for term in boosters_array:
                            if isinstance(term, str):
                                boosters.add(term.lower())

                    result[intent_enum] = boosters

            return result

        except Exception as e:
            raise RuntimeError(f"Boosters JSON okunamadı: {path}") from e
