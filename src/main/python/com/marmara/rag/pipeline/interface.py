from abc import ABC, abstractmethod

# 1. Intent Detector Interface
class IIntentDetector(ABC):
    @abstractmethod
    def detect(self, question: str):
        pass

# 2. Query Writer Interface
class IQueryWriter(ABC):
    @abstractmethod
    def write(self, question: str, intent):
        pass

# 3. Retriever Interface
class IRetriever(ABC):
    @abstractmethod
    def retrieve(self, context):
        pass

# 4. Reranker Interface
class IReranker(ABC):
    @abstractmethod
    def rerank(self, context):
        pass

# 5. Answer Agent Interface
class IAnswerAgent(ABC):
    @abstractmethod
    def answer(self, context):
        pass

# 6. Indexer Interface
class IIndexer(ABC):
    @abstractmethod
    def index(self, context):
        pass