import os
from typing import List, Tuple, Optional

# Config ve Interface'ler
from com.marmara.rag.config.config import RagConfig, ConfigDataLoader
from com.marmara.rag.stage.Pipeline import Pipeline, IPipelineStage
from com.marmara.rag.stage.stages import (
    IntentDetectionStage, QueryWritingStage, RetrievalStage, 
    RerankingStage, AnswerStage
)

# Implementasyonlar
from com.marmara.rag.data import JsonChunkStore, KeywordIndex, UnifiedIndex
from com.marmara.rag.pipeline.impl import (
    RuleIntentDetector, HeuristicQueryWriter, 
    VectorRetriever, KeywordRetriever, HybridRetriever,
    CosineReranker, SimpleReranker, 
    LlmAnswerAgent, DenseEmbeddingProvider
)

# Servisler (YENİ)
from com.marmara.rag.service.LlmProvider import GeminiLlmProvider

# Veri setleri
from com.marmara.rag.data.intent_tags import intent_tags_list

class PipelineFactory:
    """
    [GRASP: Creator] [SOLID: SRP, DIP]
    Pipeline bileşenlerini oluşturur ve bağımlılıkları (Dependency Injection) yönetir.
    """

    def __init__(self, config: RagConfig, config_path: str, trace_bus: object) -> object:

        self.config: object = config
        self.config_path: object = config_path
        self.trace_bus: object = trace_bus

    def create(self) -> Pipeline:
        stages: List[IPipelineStage] = []

        # [DI Container Mantığı]
        # LLM Servisini bir kere oluşturup ihtiyaç duyanlara dağıtıyoruz.
        print("[Factory] LLM Servisi (Gemini) başlatılıyor...")
        llm_service: object = GeminiLlmProvider()

        # 1. Intent Detection Stage (LLM Servisi Enjekte Ediliyor)
        print("[Factory] Intent Detector hazırlanıyor...")
        stages.append(IntentDetectionStage(RuleIntentDetector(intent_tags_list, llm_service)))

        # 2. Query Writing Stage
        print("[Factory] Query Writer hazırlanıyor...")
        sw_path: object = self._resolve_path(self.config.query_writer.stopwords)
        stopwords: object = ConfigDataLoader.load_stopwords(sw_path)
        stages.append(QueryWritingStage(HeuristicQueryWriter(
            stopwords  = stopwords,
            max_terms  = self.config.query_writer.max_terms
        )))

        # 3. Retrieval Stage
        print(f"[Factory] Retriever Stratejisi: {self.config.retriever.type}")
        retriever_stage, reranker_stage = self._create_retrieval_components()
        stages.append(retriever_stage)
        stages.append(reranker_stage)

        # 4. Answer Stage (LLM Servisi Enjekte Ediliyor)
        print("[Factory] Answer Agent hazırlanıyor...")
        stages.append(AnswerStage(LlmAnswerAgent(llm_service)))

        return Pipeline(stages, self.trace_bus)

    def _create_retrieval_components(self) -> Tuple[RetrievalStage, RerankingStage]:
        # Ortak bileşenler
        idx_path: object = self._resolve_path(self.config.retriever.index_path) or "data/unified_index.json"
        chunk_path: object = self._resolve_path(self.config.retriever.chunk_store_path)
        
        print(f"[Factory] Chunk Store Yükleniyor: {chunk_path}")
        chunk_store: object = JsonChunkStore.from_json(chunk_path)
        embedder: object = DenseEmbeddingProvider()

        retriever: Optional[object] = None
        reranker: Optional[object] = None

        r_type: object = self.config.retriever.type.lower() if self.config.retriever.type else "vector"

        if r_type in ["hybrid", "vector"]:
            tag_weight: object = getattr(self.config.retriever, "tag_weight", 2.0)
            retriever = HybridRetriever(
    index_path=idx_path,
    chunk_store=chunk_store,
    embedder=embedder,
    top_k=self.config.retriever.top_k,
    tag_weight=tag_weight
)
            reranker: object = CosineReranker(embedder)

        elif r_type == "keyword":
            unified_index: object = UnifiedIndex(idx_path)
            retriever: object = KeywordRetriever(unified_index, chunk_store, self.config.retriever.top_k)
            reranker: object = SimpleReranker()
        
        else:
            raise ValueError(f"Bilinmeyen Retriever Tipi: {r_type}")

        return RetrievalStage(retriever), RerankingStage(reranker)

    def _resolve_path(self, path: str) -> str:
        if not path: return None
        if os.path.isabs(path): return path
        return os.path.join(os.path.dirname(os.path.abspath(self.config_path)), path)