class RagContext:
    def __init__(self, question: str):
        # Başlangıç verisi
        self.question = question
        
        # Pipeline sürecinde dolacak alanlar
        self.intent = None           # IntentDetectionStage doldurur
        self.query_terms = []        # QueryWritingStage doldurur
        self.retrieved_hits = []     # RetrievalStage doldurur
        self.ranked_hits = []        # RerankingStage doldurur
        self.answer = None           # AnswerStage doldurur (Answer nesnesi)

    # Java kodlarında getter/setter kullanılıyorsa uyumluluk için:
    def get_question(self):
        return self.question
        
    def set_intent(self, intent):
        self.intent = intent

    def get_intent(self):
        return self.intent

    def set_query_terms(self, terms):
        self.query_terms = terms
    
    def get_query_terms(self):
        return self.query_terms
    
    def get_answer(self):
        return self.answer
    
    