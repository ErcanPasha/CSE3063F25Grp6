# src/main/python/com/marmara/rag/pipeline/impl/TemplateAnswerAgent.py

from typing import List
from com.marmara.rag.pipeline.interfaces.IAnswerAgent import IAnswerAgent
from com.marmara.rag.model.answer import Answer
from com.marmara.rag.model.hit import Hit
from com.marmara.rag.stage import RagContext
from com.marmara.rag.data import JsonChunkStore

class TemplateAnswerAgent(IAnswerAgent):

    def __init__(self, chunk_store: JsonChunkStore) -> object:

        self.chunk_store: JsonChunkStore = chunk_store
        # Basit, genel geçer bir template
        self.default_template: str = "{content}\n\n[Kaynak: Document {doc_id}, Section {chunk_id}]"

    def answer(self, context: RagContext) -> None:
        hits: List[Hit] = context.ranked_hits

        if not hits:
            context.answer = Answer("Üzgünüm, bu konuyla ilgili dokümanlarda bilgi bulamadım.", [])
            return

        # En iyi sonucu al
        top_hit: Hit = hits[0]
        chunk: object = top_hit.chunk

        content=chunk.text.strip()
        
        # Tags bilgisi context'te var, istersen logla veya template'e ekle
        # current_tags = context.get_intent_tags() 

        final_text=(
            self.default_template
            .replace("{content}", content)
            .replace("{doc_id}", str(chunk.doc_id))
            .replace("{chunk_id}", str(chunk.chunk_id))
        )

        context.answer = Answer(final_text, hits)