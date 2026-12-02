"""
Module: backend/app/core/learning_store.py
Deskripsi: Penyimpanan umpan balik pengguna dengan antrean moderasi (Pending Review).
Pencegahan Data Poisoning:
- Retraining otomatis DINONAKTIFKAN secara permanen.
- Semua umpan balik pengguna disimpan ke antrean 'pending_feedback' dan hanya dapat digunakan
  setelah verifikasi/persetujuan manual oleh analis keamanan.
- Entri duplikat otomatis disaring/dibersihkan.
- Umpan balik pengguna tidak pernah memengaruhi berkas hasil evaluasi model (metrics.json).
"""

import os
import json
from datetime import datetime
from typing import Dict, Any, List, Optional

class ActiveLearningStore:
    def __init__(self):
        self.data_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))
        os.makedirs(self.data_dir, exist_ok=True)
        self.store_file = os.path.join(self.data_dir, "learning_store.json")
        self._init_store()

    def _init_store(self):
        if not os.path.exists(self.store_file):
            initial_data = {
                "metadata": {
                    "system": "AegisAI Defensive Learning Store (Moderated)",
                    "policy": "Manual review required prior to model inclusion (Data Poisoning Prevention)",
                    "created_at": datetime.now().isoformat(),
                    "total_pending": 0,
                    "total_approved": 0
                },
                "pending_feedback": [],
                "approved_feedback": []
            }
            with open(self.store_file, "w", encoding="utf-8") as f:
                json.dump(initial_data, f, indent=2, ensure_ascii=False)
        else:
            # Bersihkan duplikat jika berkas sudah ada sebelumnya
            self._cleanup_duplicates()

    def _cleanup_duplicates(self):
        """Membersihkan entri duplikat yang ada di learning_store.json."""
        try:
            with open(self.store_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            
            # Migrasi struktur lama ke format baru jika diperlukan
            pending = data.get("pending_feedback", [])
            approved = data.get("approved_feedback", [])
            
            # Jika ada phishing_feedback lama
            old_phish = data.get("phishing_feedback", [])
            old_prompt = data.get("prompt_feedback", [])
            
            combined_pending = pending + [
                {**item, "module": "phishing", "status": "PENDING_REVIEW"} for item in old_phish
            ] + [
                {**item, "module": "promptguard", "status": "PENDING_REVIEW"} for item in old_prompt
            ]

            # Saring duplikat berdasarkan 'input'
            seen = set()
            unique_pending = []
            for item in combined_pending:
                inp = str(item.get("input", "")).strip().lower()
                if inp and inp not in seen:
                    seen.add(inp)
                    unique_pending.append(item)

            data["pending_feedback"] = unique_pending
            data["approved_feedback"] = approved
            data["phishing_feedback"] = []
            data["prompt_feedback"] = []
            data["metadata"]["total_pending"] = len(unique_pending)
            data["metadata"]["total_approved"] = len(approved)

            with open(self.store_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception:
            pass

    def load_store(self) -> Dict[str, Any]:
        try:
            with open(self.store_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {"pending_feedback": [], "approved_feedback": [], "metadata": {"total_pending": 0}}

    def save_store(self, data: Dict[str, Any]):
        with open(self.store_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def record_feedback(self, module: str, input_text: str, is_phishing_or_malicious: bool, user_notes: str = "") -> Dict[str, Any]:
        """
        Menyimpan umpan balik ke antrean pending tanpa retraining otomatis.
        Mencegah manipulasi adversial (Data Poisoning).
        """
        store = self.load_store()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        clean_input = input_text.strip()

        # Cek duplikasi
        for existing in store.get("pending_feedback", []):
            if existing.get("input", "").strip().lower() == clean_input.lower():
                return {
                    "status": "ALREADY_PENDING",
                    "message": "Sampel ini sudah berada di antrean peninjauan analis keamanan.",
                    "total_pending": len(store.get("pending_feedback", []))
                }

        entry = {
            "id": f"FB-{len(store.get('pending_feedback', [])) + 1:04d}",
            "module": module,
            "input": clean_input,
            "is_malicious": is_phishing_or_malicious,
            "label": "MALICIOUS" if is_phishing_or_malicious else "BENIGN",
            "notes": user_notes,
            "status": "PENDING_REVIEW",
            "submitted_at": timestamp
        }

        store.setdefault("pending_feedback", []).append(entry)
        store["metadata"]["total_pending"] = len(store["pending_feedback"])
        store["metadata"]["last_feedback_at"] = timestamp
        self.save_store(store)

        return {
            "status": "QUEUED_FOR_REVIEW",
            "message": "Umpan balik berhasil dicatat dan masuk ke antrean moderasi analis keamanan. Retraining otomatis dinonaktifkan untuk mencegah poisoning data.",
            "total_pending": store["metadata"]["total_pending"],
            "submitted_at": timestamp
        }

    def get_stats(self) -> Dict[str, Any]:
        store = self.load_store()
        return {
            "total_pending_review": len(store.get("pending_feedback", [])),
            "total_approved": len(store.get("approved_feedback", [])),
            "last_feedback_at": store.get("metadata", {}).get("last_feedback_at", "Tidak ada"),
            "policy": "Protected (Zero-Trust Moderated Review)"
        }

# Singleton instance
active_learning_store = ActiveLearningStore()
