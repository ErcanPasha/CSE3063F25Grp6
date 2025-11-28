# src/main/python/com/marmara/rag/pipeline/impl/TemplateAnswerAgent.py

from typing import Dict, List

from com.marmara.rag.pipeline.interfaces.IAnswerAgent import IAnswerAgent
from com.marmara.rag.model.answer import Answer
from com.marmara.rag.model.intent import Intent
from com.marmara.rag.model.hit import Hit
from com.marmara.rag.stage import RagContext
from com.marmara.rag.data import JsonChunkStore


class TemplateAnswerAgent(IAnswerAgent):

    def __init__(self, chunk_store: JsonChunkStore):
        self.chunk_store: JsonChunkStore = chunk_store

        self.templates: Dict[Intent, str] = {
            Intent.REGISTRATION: "Registration info:\n\n{content}\n\nSource: {source}",
            Intent.POLICY_FAQ: "Policy details:\n\n{content}\n\nSource: {source}",
            Intent.STAFF_LOOKUP: "Staff information:\n\n{content}\n\nSource: {source}",
            Intent.COURSE: "Course information:\n\n{content}\n\nSource: {source}",
            Intent.UNKNOWN: "{content}\n\nSource: {source}",
        }

    def answer(self, context: RagContext) -> None:
        hits: List[Hit] = context.ranked_hits

        if not hits:
            context.answer = Answer("No relevant information found.", [])
            return

        top_hit: Hit = hits[0]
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
