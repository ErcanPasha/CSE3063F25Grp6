class BatchQuestion:
   
    def __init__(self, id: str, question: str) -> object:

        """
        Soru nesnesini baslatir.
        
        Args:
            id (str): Sorunun benzersiz kimligi (Batch raporunda eslestirme icin).
            question (str): Kullanicinin sisteme yonelttigi ham soru metni.
        """
        self.id: object = id
        self.question: object = question

    def __repr__(self) -> object:

        """Debug islemlerinde nesnenin anlasilir gorunmesini saglar."""
        return f"BatchQuestion(id='{self.id}', question='{self.text[:30]}...')"