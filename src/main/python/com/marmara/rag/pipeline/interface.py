# src/rag/pipeline/interfaces/interface.py

from abc import ABC, abstractmethod
from typing import List, Any

from com.marmara.rag.model.intent import Intent
from com.marmara.rag.model.hit import Hit
from com.marmara.rag.stage import RagContext


# 1. Intent Detector Interface
class IIntentDetector(ABC):
    @abstractmethod
    def detect(self, question: str) -> Intent:
        """
        Detects the user's intent from the question.
        """
        pass


# 2. Query Writer Interface
class IQueryWriter(ABC):
    @abstractmethod
    def write(self, question: str, intent: Intent) -> List[str]:
        """
        Converts a question + intent into searchable query tokens.
        """
        pass


# 3. Retriever Interface
class IRetriever(ABC):
    @abstractmethod
    def retrieve(self, context: RagContext) -> List[Hit]:
        """
        Retrieves a set of candidate chunks based on query terms.
        """
        pass


# 4. Reranker Interface
class IReranker(ABC):
    @abstractmethod
    def rerank(self, context: RagContext) -> None:
        """
        Reorders retrieved hits based on scoring strategy.
        """
        pass


# 5. Answer Agent Interface
class IAnswerAgent(ABC):
    @abstractmethod
    def answer(self, context: RagContext) -> str:
        """
        Converts ranked chunks into a final human-readable answer.
        """
        pass


# 6. Indexer Interface
class IIndexer(ABC):
    @abstractmethod
    def index(self, context: RagContext) -> None:
        """
        Builds or updates indices required by the retriever.
        """
        pass

class IEmbeddingProvider(ABC):
    """
    Metinleri vektörel temsillere dönüştürmek için standart arayüz.
    """

    @abstractmethod
    def embed(self, text: str) -> Any:
        """
        Verilen metni vektöre (Dict, List veya Numpy Array) çevirir.
        """
        pass

    @abstractmethod
    def train(self, corpus: List[str]) -> None:
        """
        Eğer model istatistiksel ise (TF-IDF gibi) külliyat ile eğitilir.
        Pre-trained modellerde boş bırakılabilir.
        """
        pass

    @abstractmethod
    def get_state(self) -> Any:
        """Modelin durumunu (örn: idf_map) döndürür."""
        pass

    @abstractmethod
    def set_state(self, state: Any) -> None:
        """Modelin durumunu (örn: idf_map) dışarıdan yükler."""
        pass