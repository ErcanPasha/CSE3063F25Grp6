# src/rag/cli/cli_driver.py

import sys
import os
from typing import Optional

from rag.config.config import ConfigLoader, ConfigDataLoader
from rag.data.data import JsonChunkStore, KeywordIndex
from rag.pipeline.impl.rule_intent_detector import RuleIntentDetector
from rag.pipeline.impl.heuristic_query_writer import HeuristicQueryWriter
from rag.pipeline.impl.keyword_retriever import KeywordRetriever
from rag.pipeline.impl.simple_reranker import SimpleReranker
from rag.pipeline.impl.answer_agent import AnswerAgent
from rag.pipeline.impl.keyword_indexer import KeywordIndexer

from rag.stage.pipeline import Pipeline
from rag.stage.stages import (
    IntentDetectionStage,
    QueryWritingStage,
    IndexingStage,
    RetrievalStage,
    RerankingStage,
    AnswerStage,
)

from rag.trace.trace_bus import TraceBus
from rag.trace.jsonl_trace_sink import JsonlTraceSink
from rag.orchestrator.rag_orchestrator import RagOrchestrator


class CliDriver:
    """
    Main command-line driver for running the RAG system.
    """

    @staticmethod
    def main() -> None:
        args = sys.argv

        # 1. Arg kontrolü
        if len(args) < 3 or args[1] != "--config":
            CliDriver.print_usage()
            return

        config_path: str = args[2]
        print("=== CSE3063 F25 Group 6 - RAG CLI ===")
        print(f"Config Yükleniyor: {config_path}")

        # 2. Konfigürasyon yükleme
        config = ConfigLoader.load(config_path)
        trace_bus = CliDriver.setup_trace_bus()

        # 3. Pipeline + Orchestrator kurulum
        pipeline = CliDriver.create_pipeline(config, config_path, trace_bus)
        orchestrator = RagOrchestrator(pipeline)

        # 4. Tek soru modu
        question: Optional[str] = None
        if len(args) > 3:
            question = " ".join(args[3:])

        if question:
            CliDriver.handle_single_question(orchestrator, question)
            return

        # 5. İnteraktif mod
        CliDriver.run_interactive_mode(orchestrator)

    # ------------------ FACTORY LOGIC ------------------

    @staticmethod
    def create_pipeline(config, config_path: str, trace_bus: TraceBus) -> Pipeline:
        stages = []

        # A. Intent Detection
        rules_path = CliDriver.resolve_path(
            config_path, config.intent_detector.rules_file if config.intent_detector else None
        )
        intent_keywords = ConfigDataLoader.load_intent_rules(rules_path)
        stages.append(IntentDetectionStage(RuleIntentDetector(intent_keywords)))

        # B. Query Writer
        stopwords_path = CliDriver.resolve_path(
            config_path, config.query_writer.stopwords if config.query_writer else None
        )
        stopwords = ConfigDataLoader.load_stopwords(stopwords_path)

        boosters_path = CliDriver.resolve_path(
            config_path, config.query_writer.boosters if config.query_writer else None
        )
        boosters = ConfigDataLoader.load_boosters(boosters_path)

        max_terms = config.query_writer.max_terms if config.query_writer else 10
        stages.append(QueryWritingStage(HeuristicQueryWriter(stopwords, boosters, max_terms)))

        # C. Data Stores
        index_path = CliDriver.resolve_path(
            config_path, config.retriever.index_path if config.retriever else None
        )
        chunk_path = CliDriver.resolve_path(
            config_path, config.retriever.chunk_store_path if config.retriever else None
        )

        keyword_index = KeywordIndex()
        try:
            if index_path and os.path.exists(index_path):
                keyword_index = KeywordIndex.from_json(index_path)
        except Exception:
            print("Index yüklenemedi, boş index kullanılacak.")

        chunk_store = JsonChunkStore.from_json(chunk_path)
        top_k = config.retriever.top_k if config.retriever else 10

        # D. Indexing Stage
        stages.append(IndexingStage(KeywordIndexer(keyword_index, chunk_store)))

        # E. Retrieval Stage
        stages.append(RetrievalStage(KeywordRetriever(keyword_index, chunk_store, top_k)))

        # F. Reranking Stage
        stages.append(RerankingStage(SimpleReranker(15, 5.0, 3.0)))

        # G. Answer Stage
        stages.append(AnswerStage(AnswerAgent()))

        return Pipeline(stages, trace_bus)

    @staticmethod
    def setup_trace_bus() -> TraceBus:
        trace_bus = TraceBus()
        try:
            logs_dir = "logs"
            os.makedirs(logs_dir, exist_ok=True)
            trace_bus.add_sink(JsonlTraceSink("logs/trace.jsonl"))
        except Exception as e:
            print(f"[WARN] Log sistemi başlatılamadı: {e}", file=sys.stderr)

        return trace_bus

    # ---------------- HELPER METHODS -------------------

    @staticmethod
    def resolve_path(config_path: str, path: Optional[str]) -> Optional[str]:
        if not path:
            return None

        if os.path.isabs(path):
            return path

        base_dir = os.path.dirname(os.path.abspath(config_path))
        return os.path.join(base_dir, path)

    @staticmethod
    def handle_single_question(orchestrator: RagOrchestrator, question: str) -> None:
        print(f"[DEBUG] Soru işleniyor: {question}")
        answer = orchestrator.run(question)

        if answer is None:
            print("(Cevap üretilemedi.)")
        else:
            print(f"Cevap: {str(answer)}")
        print()

    @staticmethod
    def run_interactive_mode(orchestrator: RagOrchestrator) -> None:
        print("Çıkmak için 'exit' yazın.\n")
        try:
            while True:
                q = input("Soru: ").strip()

                if q.lower() == "exit":
                    print("Çıkılıyor...")
                    break

                if q:
                    CliDriver.handle_single_question(orchestrator, q)
        except (EOFError, KeyboardInterrupt):
            print("\nÇıkılıyor...")

    @staticmethod
    def print_usage() -> None:
        print("Usage:")
        print('  python cli_driver.py --config config.yaml "your question"')
        print("  python cli_driver.py --config config.yaml")
        

if __name__ == "__main__":
    CliDriver.main()
