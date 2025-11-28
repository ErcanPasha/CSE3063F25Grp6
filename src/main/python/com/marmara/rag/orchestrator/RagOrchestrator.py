# src/rag/orchestrator/rag_orchestrator.py

from typing import Optional

from com.marmara.rag.stage import Pipeline
from com.marmara.rag.stage import RagContext


class RagOrchestrator:
    """
    Orchestrates the full RAG pipeline:
    1. Creates context
    2. Executes pipeline
    3. Returns the final answer
    """

    def __init__(self, pipeline: Pipeline):
        self.pipeline: Pipeline = pipeline

    def run(self, question: str) -> Optional[str]:
        """
        Executes the pipeline end-to-end and returns final answer string.
        """
        # Create RagContext
        context = RagContext(question)

        # Run the pipeline
        self.pipeline.execute(context)

        # Return final answer
        return context.get_answer()
