# src/rag/pipeline/impl/template_answer_agent.py

from typing import Dict, List
from rag.pipeline.interfaces.IAnswerAgent import IAnswerAgent
from rag.model.answer import Answer
from rag.model.intent import Intent
from rag.model.hit import Hit
from rag.stage.rag_context import RagContext
from rag.data.data import JsonChunkStore


class TemplateAnswerAgent(IAnswerAgent):

    def __init__(self, chunk_store: JsonChunkStore):
        self.chunk_store: JsonChunkStore = chunk_store

        # Intent → template mapping (birebir Java ile aynı)
        self.templates: Dict[Intent, str] = {
            Intent.REGISTRATION: "Registration info:\n\n{content}\n\nSource: {source}",
            Intent.POLICY_FAQ: "Policy details:\n\n{content}\n\nSource: {source}",
            Intent.STAFF_LOOKUP: "Staff information:\n\n{content}\n\nSource: {source}",
            Intent.COURSE: "Course information:\n\n{content}\n\nSource: {source}",
            Intent.UNKNOWN: "{content}\n\nSource: {source}"
        }

    def answer(self, context: RagContext) -> None:
        hits: List[Hit] = context.ranked_hits  # Java: getRankedHits()

        if not hits:
            context.answer = Answer("No relevant information found.", [])
            return

        # Java: Hit top = hits.get(0)
        top_hit: Hit = hits[0]

        # Java: Chunk chunk = top.getChunk()
        chunk = top_hit.chunk

        content: str = chunk.text.strip()

        intent: Intent = context.intent
        template: str = self.templates.get(intent, self.templates[Intent.UNKNOWN])

        source = f"Document {chunk.doc_id}, Section {chunk.chunk_id}"

        final_text: str = (
            template
                .replace("{content}", content)
                .replace("{source}", source)
        )

        context.answer = Answer(final_text, hits)
