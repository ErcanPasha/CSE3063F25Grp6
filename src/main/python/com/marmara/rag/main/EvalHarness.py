from typing import Dict
import json
import os

class EvalHarness:
    """
    RAG sisteminin performansini olcen degerlendirme birimidir.
    Iteration 2 gereksinimleri olan Accuracy ve Latency raporlarini uretir.
    """

    def evaluate(self, results_path: str, ground_truth_path: str) -> object:

        # Dosya yollarini kontrol et
        if not os.path.exists(results_path) or not os.path.exists(ground_truth_path):
            print(f"[ERROR] Degerlendirme dosyalari bulunamadi: {results_path} veya {ground_truth_path}")
            return

        with open(results_path, 'r', encoding='utf-8') as f:
            results=json.load(f)
        with open(ground_truth_path, 'r', encoding='utf-8') as f:
            # ID uzerinden hizli erisim icin sozluk yapisina ceviriyoruz
            ground_truth: Dict[object, object] = {item['id']: item for item in json.load(f)}

        total=len(results)
        correct_top1: int = 0
        total_latency: float = 0.0

        print("\n--- DEGERLENDIRME ANALIZI ---")
        for res in results:
            q_id=res.get('id')
            latency=res.get('latency_ms', 0)
            total_latency += latency
            
            if q_id in ground_truth:
                expected_id=ground_truth[q_id].get('expected_chunk_id')
                top_hit_id=res.get('top_hit_id')
                
                # Accuracy kontrolu
                status: str = "FAIL"
                if top_hit_id == expected_id:
                    correct_top1 += 1
                    status: str = "PASS"
                
                print(f"ID: {q_id} | Durum: {status} | Gecikme: {latency}ms")

        accuracy=(correct_top1 / total) * 100 if total > 0 else 0
        avg_latency: object = total_latency / total if total > 0 else 0

        # Raporu olustur
        report: object = {
            "evaluation_metrics": {
                "total_questions": total,
                "simple_accuracy": f"%{accuracy:.2f}",
                "average_latency_ms": f"{avg_latency:.2f}",
                "successful_retrievals": correct_top1
            },
            "system_info": "Iteration 2 - Python Implementation"
        }

        # Raporu metadata klasorune kaydet
        report_path: str = "metadata/evaluation_report.json"
        with open(report_path, "w", encoding='utf-8') as f:
            json.dump(report, f, indent=4, ensure_ascii=False)
        
        print("\n--- FINAL EVALUATION REPORT ---")
        print(json.dumps(report, indent=4))
        print(f"[INFO] Rapor kaydedildi: {report_path}")