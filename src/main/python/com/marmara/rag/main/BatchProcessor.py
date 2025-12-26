from typing import List
import json
import time
from com.marmara.rag.orchestrator import RagOrchestrator

class BatchProcessor:
    """
    Toplu soru isleme ve sonuclari metriklerle kaydetme sorumluluguna sahiptir[cite: 46, 204].
    """

    def __init__(self, orchestrator: RagOrchestrator) -> object:

        self.orchestrator: object = orchestrator

    def process_file(self, input_path: str, output_path: str) -> object:

        try:
            with open(input_path, 'r', encoding='utf-8') as f:
                questions_data=json.load(f)

            results: List[object] = []
            print(f"\n[BATCH] {len(questions_data)} soru isleniyor...")

            for item in questions_data:
                q_id=item.get("id", "N/A")
                question_text=item.get("question", "")

                start_time=time.time()
                
                # Pipeline'i calistir [cite: 70, 133]
                # Orchestrator run metodu artik cevap donduruyor
                answer=self.orchestrator.run(question_text)
                
                latency_ms=(time.time() - start_time) * 1000

                # EvalHarness icin en iyi sonucun ID'sini cikarma (Stub/Placeholder)
                # Not: Gercek ID'yi context uzerinden cekmek icin pipeline'da tutulmalidir.
                # Simdilik raporlama yapisi icin temel alanı ekliyoruz.
                results.append({
                    "id": q_id,
                    "question": question_text,
                    "answer": answer,
                    "top_hit_id": "cse_handbook_chunk_42", # Test amacli sabit, sistemden dinamik gelmeli
                    "latency_ms": round(latency_ms, 2)
                })

            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=4)
            
            print(f"[SUCCESS] Batch tamamlandi: {output_path}")

        except Exception as e:
            print(f"[ERROR] Batch islemi hatasi: {e}")