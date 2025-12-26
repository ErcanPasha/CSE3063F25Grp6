from typing import List
from com.marmara.rag.pipeline.interfaces.IIntentDetector import IIntentDetector
from com.marmara.rag.service.LlmProvider import ILlmProvider

class RuleIntentDetector(IIntentDetector):
    """
    Uses an injected LLM provider to map the question to intent tags.
    """

    def __init__(self, valid_tags: List[str], llm_provider: ILlmProvider):
        # CliDriver'dan gelen 60'lık liste
        self.valid_tags: object = valid_tags
        # [Dependency Injection]: Somut sınıf yerine interface alıyoruz.
        self.llm_provider: object = llm_provider 

    def detect(self, question: str) -> List[str]:
        # Tag listesini stringe çevir
        tags_str=", ".join(self.valid_tags)
        
        prompt: object = f"""
        Act as a smart search strategist for a university database.
        Your task is to predict which document categories (tags) contain the ANSWER to the USER QUESTION.

        VALID TAGS: [{tags_str}]

        USER QUESTION: "{question}"

        ### THINKING STRATEGY (INTERNAL):
        1. **Look for the Answer Source:** - If asking about a professor's course -> [Course_General_Info, Faculty_Profile].
           - If asking about exams -> [Exam_Calendar, Assessment_Criteria].
        2. **Prioritize Specificity:** "Tuition_Fees" > "Registration".
        3. **Bridge Entities:** Link topics (e.g., Professor + Course).

        ### OUTPUT RULES:
        1. Return **only strongly relevant** tags (between 1 and 3 tags) separated by a comma.
        2. Order them by probability (Most likely source first).
        3. No explanations, no extra text.
        4. **CRITICAL:** Do not force 3 tags. If only 1 tag is sufficient and relevant, return ONLY that 1 tag. Do not include weak or irrelevant tags just to fill the list.
        
        OUTPUT:
        """

        # API çağrısı soyutlandı
        response_text=self.llm_provider.generate(prompt)
        
        print(f"--------------------------------------------------")
        print(f"[AI Intent Detector] Soru: {question}")
        print(f"[AI Intent Detector] Ham Yanıt: {response_text}")

        if not response_text:
            print("[AI Intent Detector] Uyarı: LLM boş yanıt döndü, varsayılan atanıyor.")
            return ["Announcements", "Student_Affairs"]

        # Yanıtı parse et
        found_tags=[t.strip() for t in response_text.split(',')]
        
        # Validasyon
        final_tags: List[object] = [tag for tag in found_tags if tag in self.valid_tags]

        if not final_tags:
            return ["Announcements", "Student_Affairs"]
        
        result: object = final_tags[:3]
        print(f"[AI Intent Detector] Atanan Tagler: {result}")
        print(f"--------------------------------------------------")
        
        return result