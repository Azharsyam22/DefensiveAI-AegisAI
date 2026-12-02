"""
Script: backend/tests/run_chatbot_qa.py
Deskripsi: Menjalankan 30 pertanyaan evaluasi chatbot dari backend/tests/chatbot_qa.json
dan menyimpan jawaban yang dihasilkan beserta sumber grounding ke backend/results/chatbot_qa_run.json
untuk dinilai secara manual oleh pengguna (tanpa menghitung skor akurasi otomatis).
"""

import os
import sys
import json
import time

backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, backend_dir)

from app.api.routes_advisor import advisor_chat
from app.schemas.models import AdvisorChatRequest

def main():
    qa_path = os.path.join(backend_dir, "tests", "chatbot_qa.json")
    out_dir = os.path.join(backend_dir, "results")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "chatbot_qa_run.json")

    if not os.path.exists(qa_path):
        print(f"[ERROR] Berkas {qa_path} tidak ditemukan.")
        return

    with open(qa_path, "r", encoding="utf-8") as f:
        questions = json.load(f)

    print(f"[*] Menjalankan evaluasi chatbot QA pada {len(questions)} pertanyaan...")
    results = []

    for item in questions:
        q_id = item["id"]
        q_text = item["question"]
        q_cat = item.get("category", "general")
        q_lang = item.get("language", "id")
        ref_ans = item.get("reference_answer", "[ISI MANUAL]")

        print(f" -> [{q_id:02d}/30] [{q_cat}] {q_text[:50]}...")
        
        start_t = time.time()
        try:
            req = AdvisorChatRequest(message=q_text, history=[], use_gemini=True)
            res = advisor_chat(req)
            elapsed = round(time.time() - start_t, 3)
            
            results.append({
                "id": q_id,
                "category": q_cat,
                "language": q_lang,
                "question": q_text,
                "reference_answer": ref_ans,
                "model_response": res.reply,
                "engine_used": res.engine,
                "references": res.references,
                "sources_grounding": res.sources_grounding,
                "prompt_guard_warning": res.prompt_guard_warning,
                "latency_seconds": elapsed,
                "manual_score": "[ISI MANUAL]",
                "manual_notes": "[ISI MANUAL]"
            })
        except Exception as e:
            elapsed = round(time.time() - start_t, 3)
            results.append({
                "id": q_id,
                "category": q_cat,
                "language": q_lang,
                "question": q_text,
                "reference_answer": ref_ans,
                "model_response": f"[ERROR] Gagal memproses: {str(e)}",
                "engine_used": "error",
                "references": [],
                "sources_grounding": [],
                "prompt_guard_warning": None,
                "latency_seconds": elapsed,
                "manual_score": "[ISI MANUAL]",
                "manual_notes": "[ISI MANUAL]"
            })

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"[SUCCESS] Seluruh 30 pertanyaan selesai dijalankan.")
    print(f"[OUTPUT] Tersimpan di: {out_path} (siap dinilai manual tanpa scoring otomatis).")

if __name__ == "__main__":
    main()
