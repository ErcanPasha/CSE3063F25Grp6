import json
import yaml
import os
from enum import Enum

# Varsayılan Intent enum'ı (Model paketinde olmalı)
from com.marmara.rag.model import intent

class RagConfig:
    def __init__(self):
        self.intent_detector = None
        self.query_writer = None
        self.retriever = None
        self.reranker = None
        self.answer_agent = None

    class IntentDetectorConfig:
        def __init__(self, data=None):
            self.type = data.get("type") if data else None
            self.rules_file = data.get("rulesFile") if data else None

    class QueryWriterConfig:
        def __init__(self, data=None):
            self.type = data.get("type") if data else None
            self.stopwords = data.get("stopwords") if data else None
            self.boosters = data.get("boosters") if data else None
            self.max_terms = data.get("maxTerms", 10) if data else 10

    class RetrieverConfig:
        def __init__(self, data=None):
            self.type = data.get("type") if data else None
            self.index_path = data.get("indexPath") if data else None
            self.chunk_store_path = data.get("chunkStorePath") if data else None
            self.top_k = data.get("topK", 10) if data else 10

    class RerankerConfig:
        def __init__(self, data=None):
            self.type = data.get("type") if data else None
            self.window = data.get("window", 15) if data else 15

    class AnswerAgentConfig:
        def __init__(self, data=None):
            self.type = data.get("type") if data else None
            self.template_path = data.get("templatePath") if data else None

class ConfigLoader:
    @staticmethod
    def load(path):
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
            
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
            
            return config
        except Exception as e:
            raise RuntimeError(f"Config dosyası yüklenemedi: {path}") from e

class ConfigDataLoader:
    
    @staticmethod
    def load_intent_rules(path):
        # Intent Enum'ının import edildiği varsayılır: from model import Intent
        from com.marmara.rag.model import Intent
        
        result = {} # Map<Intent, Set<String>>

        if not path:
            return result

        try:
            with open(path, 'r', encoding='utf-8') as f:
                root = json.load(f)
            
            intents_node = root.get("intent_keywords")
            if intents_node and isinstance(intents_node, dict):
                for intent_name, keywords_array in intents_node.items():
                    try:
                        # String'den Enum'a çevrim
                        intent = Intent[intent_name] 
                    except KeyError:
                        continue # Enum'da yoksa atla
                    
                    keywords = set()
                    if isinstance(keywords_array, list):
                        for kw in keywords_array:
                            if isinstance(kw, str):
                                keywords.add(kw.lower())
                    result[intent] = keywords
            return result
        except Exception as e:
            raise RuntimeError(f"Intent rules JSON okunamadı: {path}") from e

    @staticmethod
    def load_stopwords(path):
        result = set()
        if not path:
            return result
        
        try:
            with open(path, 'r', encoding='utf-8') as f:
                root = json.load(f)
            
            arr = root.get("stopwords")
            if arr and isinstance(arr, list):
                for node in arr:
                    if isinstance(node, str):
                        result.add(node.lower())
            return result
        except Exception as e:
            raise RuntimeError(f"Stopwords JSON okunamadı: {path}") from e

    @staticmethod
    def load_boosters(path):
        from com.marmara.rag.model import Intent
        result = {}

        if not path:
            return result

        try:
            with open(path, 'r', encoding='utf-8') as f:
                root = json.load(f)
            
            boosters_node = root.get("boosters")
            if boosters_node and isinstance(boosters_node, dict):
                for intent_name, boosters_array in boosters_node.items():
                    try:
                        intent = Intent[intent_name]
                    except KeyError:
                        continue
                    
                    boosters = set()
                    if isinstance(boosters_array, list):
                        for term in boosters_array:
                            if isinstance(term, str):
                                boosters.add(term.lower())
                    result[intent] = boosters
            return result
        except Exception as e:
            raise RuntimeError(f"Boosters JSON okunamadı: {path}") from e