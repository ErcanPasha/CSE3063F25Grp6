import numpy as np
from typing import List
from com.marmara.rag.pipeline.interface import IReranker, IEmbeddingProvider
from com.marmara.rag.stage.Pipeline import RagContext
from com.marmara.rag.model.hit import Hit

class CosineReranker(IReranker):
    """
    SOLID ve Dependency Inversion prensiplerine uygun Reranker.
    Vektör üretme işini IEmbeddingProvider'a delege eder.
    """

    def __init__(self, embedder: IEmbeddingProvider) -> object:

        # Bağımlılığı dışarıdan alıyoruz (Dependency Injection)
        self.embedder: object = embedder

    def rerank(self, context: RagContext) -> None:
        hits=context.get_retrieved_hits()
        query=context.get_question()

        if not hits:
            context.set_ranked_hits([])
            return

        # 1. Sorguyu dışarıdaki embedder ile vektöre çevir
        # (İster TF-IDF ister Sentence-Transformers olsun, bu kod değişmez!)
        query_vec=np.array(self.embedder.embed(query)).astype('float32')

        for hit in hits:
            # 2. Dokümanı aynı embedder ile vektöre çevir
            doc_text=hit.chunk.text if hasattr(hit.chunk, 'text') else str(hit.chunk)
            doc_vec=np.array(self.embedder.embed(doc_text)).astype('float32')
            
            # 3. Matematiksel hesaplama (Numpy ile hızlı ve jenerik)
            similarity=self._cosine_sim(query_vec, doc_vec)
            hit.score = float(similarity)

        # 4. Sıralama ve Sonuçları Yazma
        hits.sort(key=lambda x: x.score, reverse=True)
        context.set_ranked_hits(hits)

    def _cosine_sim(self, v1: np.ndarray, v2: np.ndarray) -> float:
        """Numpy kullanarak her türlü boyuttaki vektör için benzerlik hesaplar."""
        norm1=np.linalg.norm(v1)
        norm2=np.linalg.norm(v2)
        if norm1 == 0 or norm2 == 0:
            return 0.0
        return np.dot(v1, v2) / (norm1 * norm2)