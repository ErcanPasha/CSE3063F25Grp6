class BatchQuestion:
   
    def __init__(self, id: str, question: str):
        """
        Soru nesnesini baslatir.
        
        Args:
            id (str): Sorunun benzersiz kimligi (Batch raporunda eslestirme icin).
            question (str): Kullanicinin sisteme yonelttigi ham soru metni.
        """
        self.id = id
        self.question = question

    def __repr__(self):
        """Debug islemlerinde nesnenin anlasilir gorunmesini saglar."""
        return f"BatchQuestion(id='{self.id}', question='{self.text[:30]}...')"