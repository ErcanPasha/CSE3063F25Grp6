from datetime import datetime
import sys
import os
from typing import Optional

from com.marmara.rag.config.config import ConfigLoader, ConfigDataLoader
from com.marmara.rag.data import JsonChunkStore, KeywordIndex
from com.marmara.rag.pipeline.impl import CosineReranker, DenseEmbeddingProvider, RuleIntentDetector, VectorRetriever
from com.marmara.rag.pipeline.impl import HeuristicQueryWriter, KeywordRetriever, SimpleReranker, TemplateAnswerAgent
from com.marmara.rag.data import KeywordIndexer
from com.marmara.rag.data import IndexEntry
from com.marmara.rag.data import VectorIndexer
from com.marmara.rag.data.VectorIndexer import VectorIndexer
from com.marmara.rag.data import UnifiedIndex

# --- YENI IMPORTLAR (Decomposer Dahil) ---
from com.marmara.rag.data.QueryCache import QueryCache
from com.marmara.rag.pipeline.impl.RuleQueryDecomposer import RuleQueryDecomposer
# -----------------------------------------

from com.marmara.rag.pipeline.interface import IEmbeddingProvider
from com.marmara.rag.stage.Pipeline import Pipeline
from com.marmara.rag.stage.stages import IntentDetectionStage, QueryWritingStage, IndexingStage, RetrievalStage, RerankingStage, AnswerStage
from com.marmara.rag.trace.TraceBus import TraceBus
from com.marmara.rag.trace.JsonlTraceSink import JsonlTraceSink
from com.marmara.rag.orchestrator.RagOrchestrator import RagOrchestrator
from com.marmara.rag.main.BatchProcessor import BatchProcessor
from com.marmara.rag.main.EvalHarness import EvalHarness

class CliDriver:
    @staticmethod
    def main() -> None:
        args = sys.argv
        if len(args) < 3 or args[1] != "--config":
            CliDriver.print_usage()
            return

        config_path = args[2]
        config = ConfigLoader.load(config_path)
        trace_bus = CliDriver.setup_trace_bus()
        pipeline = CliDriver.create_pipeline(config, config_path, trace_bus)
        
        # --- INITIALIZATION (Iteration 2) ---
        
# src/main/python/com/marmara/rag/main/CliDriver.py

        if "--index" in sys.argv:
            print("\n--- [MOD] Çevrimdışı İndeksleme Başlatıldı ---")
            
            # 1. Yeni 'indexer' bölümünden yolları çekiyoruz
            chunkStorePath = CliDriver.resolve_path(config_path, config.indexer.chunkStorePath)
            vectorIndexPath = CliDriver.resolve_path(config_path, config.indexer.vectorIndexPath)
            keywordIndexPath = CliDriver.resolve_path(config_path, config.indexer.keywordIndexPath)

            # 2. Bileşenleri Hazırla
            print(f"[Bilgi] Kaynak Chunk Store: {chunkStorePath}")
            chunk_store = JsonChunkStore.from_json(chunkStorePath)
            
            embedder = DenseEmbeddingProvider()
            keyword_index_obj = KeywordIndex(keywordIndexPath)
            # 3. Indexer Stratejilerini Tanımla
            indexers = [
                VectorIndexer(vectorIndexPath, chunk_store, embedder),
                KeywordIndexer(keyword_index_obj, chunk_store)
            ]

            # 4. Hepsini Sırayla Çalıştır
            for indexer in indexers:
                print(f"\n[İşlem] {indexer.__class__.__name__} yürütülüyor...")
                indexer.index()

            print("\n[BAŞARILI] İndeksleme tamamlandı. Çıkılıyor.")
            sys.exit(0)
            
        # 1. Cache
        cache = QueryCache()
        
        # 2. Decomposer (Soru Parcalayici)
        decomposer = RuleQueryDecomposer()
        
        # 3. Orchestrator'a bagimliliklari enjekte et (DIP)
        orchestrator = RagOrchestrator(pipeline, cache, decomposer)

        # --- BATCH & EVALUATION MODU ---
        if "--batch" in args:
            try:
                batch_idx = args.index("--batch")
                input_file = args[batch_idx + 1]
                output_file = "metadata/batch_results.json"
                
                processor = BatchProcessor(orchestrator)
                processor.process_file(input_file, output_file)
                
                harness = EvalHarness()
                harness.evaluate(output_file, "metadata/ground_truth.json")
            except Exception as e:
                print(f"[HATA] Batch/Eval sureci aksadi: {e}")
            return

        # Tekli soru modu...
        if len(args) > 3:
            CliDriver.handle_single_question(orchestrator, " ".join(args[3:]))
        else:
            CliDriver.run_interactive_mode(orchestrator)

    @staticmethod
    def create_pipeline(config, config_path, trace_bus):
        stages = []
        rules_path = CliDriver.resolve_path(config_path, config.intent_detector.rules_file)
        intent_keywords = ConfigDataLoader.load_intent_rules(rules_path) 
        stages.append(IntentDetectionStage(RuleIntentDetector(intent_keywords)))

        sw_path = CliDriver.resolve_path(config_path, config.query_writer.stopwords)
        boost_path = CliDriver.resolve_path(config_path, config.query_writer.boosters)
        # HeuristicQueryWriter burada kullaniliyor - Kodunda sorun yok
        stages.append(QueryWritingStage(HeuristicQueryWriter(
            ConfigDataLoader.load_stopwords(sw_path), 
            ConfigDataLoader.load_boosters(boost_path), 
            config.query_writer.max_terms)))

        idx_path = CliDriver.resolve_path(config_path, config.retriever.index_path) or "data/unified_index.json"
        chunk_path = CliDriver.resolve_path(config_path, config.retriever.chunk_store_path)
        chunk_store = JsonChunkStore.from_json(chunk_path)
        unified_index = UnifiedIndex(idx_path)
        embedder = DenseEmbeddingProvider()
        
        if config.retriever.type.lower() == "vector":
            stages.append(RetrievalStage(VectorRetriever(idx_path, chunk_store, embedder, config.retriever.top_k)))
            stages.append(RerankingStage(CosineReranker(embedder)))
        else:
            stages.append(RetrievalStage(KeywordRetriever(unified_index, chunk_store, config.retriever.top_k)))
            stages.append(RerankingStage(SimpleReranker()))

        stages.append(AnswerStage(TemplateAnswerAgent(chunk_store)))
        return Pipeline(stages, trace_bus)

    @staticmethod
    def setup_trace_bus():
        trace_bus = TraceBus()
        os.makedirs("logs", exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        trace_bus.add_sink(JsonlTraceSink(f"logs/run-{timestamp}.jsonl"))
        return trace_bus

    @staticmethod
    def resolve_path(cp, p):
        if not p: return None
        return p if os.path.isabs(p) else os.path.join(os.path.dirname(os.path.abspath(cp)), p)

    @staticmethod
    def handle_single_question(orch, q):
        print(f"Cevap: {orch.run(q)}")

    @staticmethod
    def run_interactive_mode(orch):
        print("Cikmak icin 'exit' yazin.")
        while True:
            q = input("Soru: ").strip()
            if q.lower() == 'exit': break
            CliDriver.handle_single_question(orch, q)

    @staticmethod
    def print_usage():
        print("Usage: python -m com.marmara.rag.main.CliDriver --config config.yaml --batch questions.json")

if __name__ == "__main__":
    CliDriver.main()