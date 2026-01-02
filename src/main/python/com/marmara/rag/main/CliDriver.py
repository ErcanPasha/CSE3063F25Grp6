import sys
import os
from datetime import datetime

# Sadece Config, Factory ve Orchestrator import ediyoruz. 
# Diğer tüm karmaşık importlar Factory'e taşındı.
from com.marmara.rag.config.config import ConfigLoader
from com.marmara.rag.factory.PipelineFactory import PipelineFactory
from com.marmara.rag.orchestrator.RagOrchestrator import RagOrchestrator
from com.marmara.rag.data.QueryCache import QueryCache
from com.marmara.rag.trace.TraceBus import TraceBus
from com.marmara.rag.trace.JsonlTraceSink import JsonlTraceSink

# Batch ve Eval (Eğer kullanacaksan)
from com.marmara.rag.main.BatchProcessor import BatchProcessor
from com.marmara.rag.main.EvalHarness import EvalHarness

class CliDriver:
    """
    [GRASP: Controller]
    Kullanıcı arayüzünü (CLI) yönetir. İş mantığı (Business Logic) içermez.
    """
    
    @staticmethod
    def main() -> None:
        args: object = sys.argv
        if len(args) < 3 or args[1] != "--config":
            CliDriver.print_usage()
            return

        config_path: object = args[2]
        print(f"--- RAG Sistemi Başlatılıyor (Config: {config_path}) ---")
        
        # 1. Konfigürasyon Yükle
        config: object = ConfigLoader.load(config_path)
        
        # 2. Trace (Loglama) Sistemini Kur
        trace_bus: object = CliDriver.setup_trace_bus()

        # 3. İndeksleme Modu Kontrolü (Burası da ayrı bir sınıfa alınabilir ama şimdilik burada kalsın)
        if "--index" in sys.argv:
            CliDriver.run_indexing_mode(config, config_path)
            return

        # 4. Pipeline Oluştur
        factory = PipelineFactory(config, config_path, trace_bus)
        pipeline = factory.create()

        # 5. Orchestrator Kurulumu (Dependency Injection)
        cache = QueryCache()

        orchestrator = RagOrchestrator(pipeline, cache)

        # 6. Çalışma Modunu Seç (Batch veya Interactive)
        if "--batch" in args:
            CliDriver.run_batch_mode(orchestrator, args)
        elif len(args) > 3:
            CliDriver.handle_single_question(orchestrator, " ".join(args[3:]))
        else:
            CliDriver.run_interactive_mode(orchestrator)

    @staticmethod
    def run_indexing_mode(config: object, config_path: object) -> object:

        """İndeksleme işlemleri için yardımcı metod."""
        # Not: Indexer sınıflarını burada import ediyoruz ki normal çalışmada yük olmasın (Lazy Import)
        from com.marmara.rag.data import JsonChunkStore, KeywordIndex, VectorIndexer, KeywordIndexer
        from com.marmara.rag.pipeline.impl import DenseEmbeddingProvider
        
        print("\n--- [MOD] Çevrimdışı İndeksleme Başlatıldı ---")
        # Path çözümleme mantığı Factory içinde de var, burada basitçe tekrar edilebilir veya util yapılabilir.
        base_dir: object = os.path.dirname(os.path.abspath(config_path))
        
        chunk_path: object = os.path.join(base_dir, config.indexer.chunkStorePath)
        vec_path: object = os.path.join(base_dir, config.indexer.vectorIndexPath)
        kw_path: object = os.path.join(base_dir, config.indexer.keywordIndexPath)

        print(f"[Bilgi] Kaynak Chunk Store: {chunk_path}")
        chunk_store: object = JsonChunkStore.from_json(chunk_path)
        embedder: object = DenseEmbeddingProvider()
        keyword_index_obj: object = KeywordIndex(kw_path)

        indexers: object = [
            VectorIndexer(vec_path, chunk_store, embedder),
            KeywordIndexer(keyword_index_obj, chunk_store)
        ]

        for indexer in indexers:
            print(f"\n[İşlem] {indexer.__class__.__name__} yürütülüyor...")
            indexer.index()
        
        print("\n[BAŞARILI] İndeksleme tamamlandı.")

    @staticmethod
    def run_batch_mode(orchestrator: object, args: object) -> object:

        try:
            batch_idx: object = args.index("--batch")
            input_file: object = args[batch_idx + 1]
            output_file: str = "metadata/batch_results.json"
            
            processor: object = BatchProcessor(orchestrator)
            processor.process_file(input_file, output_file)
            
            harness: object = EvalHarness()
            harness.evaluate(output_file, "metadata/ground_truth.json")
        except Exception as e:
            print(f"[HATA] Batch süreci hatası: {e}")

    @staticmethod
    def setup_trace_bus() -> object:

        trace_bus: object = TraceBus()
        os.makedirs("logs", exist_ok=True)
        timestamp: object = datetime.now().strftime("%Y%m%d-%H%M%S")
        trace_bus.add_sink(JsonlTraceSink(f"logs/run-{timestamp}.jsonl"))
        return trace_bus

    @staticmethod
    def handle_single_question(orch: object, q: object) -> object:

        print(f"\nSoru: {q}")
        print("-" * 50)
        resp: object = orch.run(q)
        print(f"Cevap:\n{resp}")
        print("-" * 50)

    @staticmethod
    def run_interactive_mode(orch: object) -> object:

        print("\n--- RAG Sistemi Hazır (Interactive) ---")
        print("Çıkmak için 'exit' yazın.")
        while True:
            try:
                q: object = input("\nSoru: ").strip()
                if q.lower() == 'exit': break
                if not q: continue
                resp: object = orch.run(q)
                print(f"\nCevap:\n{resp}")
                print("-" * 50)
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"[HATA]: {e}")

    @staticmethod
    def print_usage() -> object:

        print("Kullanım: python -m com.marmara.rag.main.CliDriver --config config.yaml [seçenekler]")

if __name__ == "__main__":
    CliDriver.main()