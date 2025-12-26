from typing import List
from com.marmara.rag.pipeline.interfaces.IAnswerAgent import IAnswerAgent
from com.marmara.rag.model.answer import Answer
from com.marmara.rag.model.hit import Hit
from com.marmara.rag.stage import RagContext
from com.marmara.rag.service.LlmProvider import ILlmProvider

class LlmAnswerAgent(IAnswerAgent):
    """
    Retrieves the top ranked chunks and uses an injected LLM Provider 
    to generate a natural language answer.
    """

    def __init__(self, llm_provider: ILlmProvider) -> object:

        # [Dependency Injection]
        self.llm_provider: object = llm_provider

    def answer(self, context: RagContext) -> None:
        # 1. En iyi 5 chunk'ı al (Daha az veri = Daha az halüsinasyon)
        hits: List[Hit] = context.ranked_hits[:7]

        if not hits:
            context.answer = Answer("Üzgünüm, veri tabanında bu konuyla ilgili bilgi bulunamadı.", [])
            return

        # 2. Context Metnini Oluştur
        context_text: str = ""
        for i, hit in enumerate(hits):
            chunk: object = hit.chunk
            source_info: object = f"[Source ID: {chunk.doc_id}]"
            context_text += f"--- CHUNK {i+1} {source_info} ---\n{chunk.text}\n\n"

        # 3. Prompt Hazırla
        prompt: object = f"""
        You are a helpful academic assistant. Answer the USER QUESTION using ONLY the CONTEXT CHUNKS provided below.

        STRICT GUIDELINES:
        1. **NATURAL LANGUAGE:** Use complete, professional sentences. (e.g., "He received his degree from X University.")
        2. **CONCISE:** Keep it brief (max 3-4 sentences).
        3. **PARTIAL ANSWERS:** If only part of the answer is found, explicitely state what is missing.
        4. **NO HALLUCINATION:** Do not invent information.
        5. **LANGUAGE:** Respond in the same language as the USER QUESTION (Turkish).

        CONTEXT CHUNKS:
        {context_text}

        USER QUESTION:
        "{context.question}"

        ANSWER:
        """

        # 4. LLM Çağrısı (Gateway üzerinden)
        generated_text: object = self.llm_provider.generate(prompt)
        
        if not generated_text:
            generated_text: str = "Cevap oluşturulurken bir hata meydana geldi."

        context.answer = Answer(generated_text, hits)