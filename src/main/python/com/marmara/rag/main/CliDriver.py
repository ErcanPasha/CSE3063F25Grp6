import sys
import os
import json

from com.marmara.rag.config import ConfigLoader, ConfigDataLoader
from com.marmara.rag.data import JsonChunkStore, KeywordIndex
from com.marmara.rag.pipeline.impl import RuleIntentDetector, HeuristicQueryWriter, KeywordRetriever, SimpleReranker, TemplateAnswerAgent, KeywordIndexer
from com.marmara.rag.stage import Pipeline
from com.marmara.rag.stage.stages import IntentDetectionStage, QueryWritingStage, IndexingStage, RetrievalStage, RerankingStage, AnswerStage
from com.marmara.rag.trace import TraceBus, JsonlTraceSink
from com.marmara.rag.orchestrator import RagOrchestrator

class CliDriver:
    @staticmethod
    def main():
        args = sys.argv
        
        # 1. Argüman Kontrolü
        if len(args) < 3 or args[1] != "--config":
            CliDriver.print_usage()
            return

        config_path = args[2]
        print("=== CSE3063 F25 Group 6 - RAG CLI ===")
        print(f"Config Yükleniyor: {config_path}")

        # 2. Konfigürasyon ve Loglama Kurulumu
        # ConfigLoader ve TraceBus sınıflarının var olduğu varsayılıyor
        config = ConfigLoader.load(config_path)
        trace_bus = CliDriver.setup_trace_bus()

        # 3. Pipeline ve Orchestrator Kurulumu (Factory mantığı burada)
        pipeline = CliDriver.create_pipeline(config, config_path, trace_bus)
        orchestrator = RagOrchestrator(pipeline)

        # 4. Tek Soru veya İnteraktif Mod Kontrolü
        question = None
        if len(args) > 3:
            question = " ".join(args[3:])

        if question:
            CliDriver.handle_single_question(orchestrator, question)
            return

        # İnteraktif Mod
        CliDriver.run_interactive_mode(orchestrator)

    # --- YAPILANDIRMA METOTLARI (FACTORY LOGIC) ---

    @staticmethod
    def create_pipeline(config, config_path, trace_bus):
        stages = []

        # A. Intent Detection
        rules_path = CliDriver.resolve_path(config_path, config.intent_detector.rules_file if config.intent_detector else None)
        intent_keywords = ConfigDataLoader.load_intent_rules(rules_path)
        stages.append(IntentDetectionStage(RuleIntentDetector(intent_keywords)))

        # B. Query Writing
        stopwords_path = CliDriver.resolve_path(config_path, config.query_writer.stopwords if config.query_writer else None)
        stopwords = ConfigDataLoader.load_stopwords(stopwords_path)
        
        boosters_path = CliDriver.resolve_path(config_path, config.query_writer.boosters if config.query_writer else None)
        boosters = ConfigDataLoader.load_boosters(boosters_path)
        
        max_terms = config.query_writer.max_terms if config.query_writer else 10

        stages.append(QueryWritingStage(HeuristicQueryWriter(stopwords, boosters, max_terms)))

        # C. Data Stores (Index & ChunkStore)
        index_path = CliDriver.resolve_path(config_path, config.retriever.index_path if config.retriever else None)
        chunk_path = CliDriver.resolve_path(config_path, config.retriever.chunk_store_path if config.retriever else None)

        keyword_index = KeywordIndex()
        try:
            if index_path and os.path.exists(index_path):
                keyword_index = KeywordIndex.from_json(index_path)
        except Exception as e:
            print("Index yüklenemedi veya bulunamadı, boş başlatılıyor.")

        chunk_store = JsonChunkStore.from_json(chunk_path)
        top_k = config.retriever.top_k if config.retriever else 10

        # D. Indexing Stage (Lazy Load)
        stages.append(IndexingStage(KeywordIndexer(keyword_index, chunk_store)))

        # E. Retrieval Stage
        stages.append(RetrievalStage(KeywordRetriever(keyword_index, chunk_store, top_k)))

        # F. Reranking Stage
        stages.append(RerankingStage(SimpleReranker(15, 5.0, 3.0)))

        # G. Answer Stage
        stages.append(AnswerStage(TemplateAnswerAgent()))

        return Pipeline(stages, trace_bus)

    @staticmethod
    def setup_trace_bus():
        trace_bus = TraceBus()
        try:
            logs_dir = "logs"
            if not os.path.exists(logs_dir):
                os.makedirs(logs_dir)
            trace_bus.add_sink(JsonlTraceSink("logs/trace.jsonl"))
        except Exception as e:
            print(f"[WARN] Log sistemi başlatılamadı: {e}", file=sys.stderr)
        return trace_bus

    # --- YARDIMCI METOTLAR ---

    @staticmethod
    def resolve_path(config_path, path):
        if not path:
            return None
        
        # Eğer path mutlak (absolute) ise direkt döndür
        if os.path.isabs(path):
            return path
            
        # Config dosyasının bulunduğu dizine göre path oluştur
        base_dir = os.path.dirname(os.path.abspath(config_path))
        return os.path.join(base_dir, path)

    @staticmethod
    def handle_single_question(orchestrator, question):
        print(f"[DEBUG] Soru işleniyor: {question}")
        answer = orchestrator.run(question)
        if answer is None:
            print("(Cevap üretilemedi.)")
        else:
            print(f"Cevap: {str(answer)}")
        print()

    @staticmethod
    def run_interactive_mode(orchestrator):
        print("Çıkmak için 'exit' yazın.\n")
        try:
            while True:
                # Python'da scanner yerine input kullanılır
                q = input("Soru: ")
                
                if q is None: 
                    break
                q = q.strip()
                if not q:
                    continue
                if q.lower() == "exit":
                    print("Çıkılıyor...")
                    break
                CliDriver.handle_single_question(orchestrator, q)
        except (EOFError, KeyboardInterrupt):
            print("\nÇıkılıyor...")

    @staticmethod
    def print_usage():
        print("Usage:")
        print('  python cli_driver.py --config config.yaml "your question"')
        print("  python cli_driver.py --config config.yaml")

if __name__ == "__main__":
    CliDriver.main()