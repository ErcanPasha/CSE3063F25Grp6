from abc import ABC, abstractmethod
import os
from dotenv import load_dotenv
from google import genai

# .env yükle
load_dotenv()

class ILlmProvider(ABC):
    """
    [SOLID: Dependency Inversion Interface]
    Sistemin LLM ihtiyacını tanımlayan kontrat.
    Markadan (Gemini, OpenAI) bağımsızdır.
    """
    @abstractmethod
    def generate(self, prompt: str) -> str:
        pass

class GeminiLlmProvider(ILlmProvider):
    """
    [SOLID: Single Responsibility]
    Sadece Google Gemini API ile teknik iletişimi yönetir.
    Hata yakalama ve API Key kontrolü buradadır.
    """
    def __init__(self, model_name: str = "gemini-2.0-flash") -> object:

        self.model_name: object = model_name
        
        api_key: object = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY bulunamadı! .env dosyasını kontrol et.")
            
        self.client: object = genai.Client(api_key=api_key)

    def generate(self, prompt: str) -> str:
        try:
            response: object = self.client.models.generate_content(
                model = self.model_name,
                contents = prompt
            )
            return response.text.strip()
        except Exception as e:
            print(f"[GeminiLlmProvider] Kritik Hata: {e}")
            return "" # Hata durumunda boş string dön, çağıran sınıf fallback yapsın.