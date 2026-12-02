"""
Script: backend/ml/run_all.py
Deskripsi: Orchestrator eksekusi satu perintah seluruh pipeline penelitian & evaluasi empiris AegisAI:
1. Audit dataset dan deteksi bias/artefak struktural (audit_dataset.py)
2. Bukti empiris shortcut learning regex vs decision tree (shortcut_analysis.py)
3. Audit celah keamanan whitelist sebelum vs sesudah (whitelist_audit.py)
4. Pengunduhan & validasi dataset sumber ketiga (download_third_source.py)
5. Matriks eksperimen 3 setelan fitur x 4 transfer lintas-dataset x 2 model + Bootstrap 95% CI (experiment_matrix.py)
6. Pelatihan model produksi host-only terpadu + evaluasi test set hold-out resmi (train_production_model.py)
7. Konsolidasi berkas backend/results/metrics.json terpadu untuk backend API dan UI.

ATURAN INTEGRITAS ILMIAH:
- DILARANG menulis angka metrik (accuracy, precision, recall, F1, roc_auc, sample size) secara manual/hardcoded.
- Seluruh angka dihitung dinamis dari hasil eksekusi skrip dan pengujian model pada dataset nyata.
- system_decomposition dihitung dinamis pada SET UJI YANG SAMA (test_split.csv).
- Jika data pengujian belum tersedia, kembalikan 'belum dievaluasi'.
"""

import os
import sys
import json
import time
from datetime import datetime

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from backend.ml.audit_dataset import main as run_audit
from backend.ml.shortcut_analysis import run_shortcut_analysis
from backend.ml.whitelist_audit import run_whitelist_audit
from backend.ml.download_third_source import attempt_download_third_source
from backend.ml.experiment_matrix import run_full_experiment_matrix
from backend.ml.train_production_model import train_host_only_production_model

RESULTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "results"))
MODELS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "models"))
CONSOLIDATED_METRICS_PATH = os.path.join(RESULTS_DIR, "metrics.json")
TEST_SPLIT_PATH = os.path.join(RESULTS_DIR, "test_split.csv")
MODEL_PATH = os.path.join(MODELS_DIR, "phishing_model.joblib")

def compute_system_decomposition_dynamically(test_split_path: str, model_path: str):
    """
    Menghitung dekomposisi kinerja sistem pertahanan secara dinamis pada SET UJI YANG SAMA.
    Membandingkan:
    1. ml_only: Inferensi model ML host-only murni
    2. whitelist_only: Hardened whitelist domain murni
    3. combined_system: Pertahanan terpadu (Whitelist menimpa domain resmi sah, Model ML menganalisis sisanya)
    Jika data uji atau model tidak ditemukan, mengembalikan string 'belum dievaluasi'.
    """
    if not os.path.exists(test_split_path) or not os.path.exists(model_path):
        return "belum dievaluasi"

    try:
        import joblib
        import pandas as pd
        import numpy as np
        from sklearn.metrics import roc_auc_score, accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
        from backend.ml.features import extract_features_host_only
        from backend.ml.normalization import extract_host_only
        from backend.app.models.phishing_detector import PhishingDetector

        detector = PhishingDetector()
        artifact = joblib.load(model_path)
        model = artifact.get("model")
        metadata = artifact.get("metadata", {})
        threshold = float(metadata.get("classification_threshold", 0.50))

        if model is None:
            return "belum dievaluasi"

        df_test = pd.read_csv(test_split_path)
        if len(df_test) == 0 or "url" not in df_test.columns or "true_label" not in df_test.columns:
            return "belum dievaluasi"

        urls = df_test["url"].astype(str).tolist()
        y_true = df_test["true_label"].values
        n_samples = len(df_test)
        prevalence = float(y_true.mean())

        # Ekstraksi fitur host-only untuk seluruh URL uji
        X_test = np.array([extract_features_host_only(extract_host_only(u)) for u in urls])
        probs_ml = model.predict_proba(X_test)[:, 1]
        preds_ml = (probs_ml >= threshold).astype(int)

        # 1. Lapisan ML-Only
        cm_m = confusion_matrix(y_true, preds_ml)
        tn_m, fp_m, fn_m, tp_m = cm_m.ravel()
        ml_only_result = {
            "model_name": "Host-Only ML Classifier",
            "accuracy": round(float(accuracy_score(y_true, preds_ml)), 4),
            "precision": round(float(precision_score(y_true, preds_ml, zero_division=0)), 4),
            "recall": round(float(recall_score(y_true, preds_ml, zero_division=0)), 4),
            "f1_score": round(float(f1_score(y_true, preds_ml, zero_division=0)), 4),
            "roc_auc": round(float(roc_auc_score(y_true, probs_ml)), 4),
            "confusion_matrix": {"tp": int(tp_m), "fp": int(fp_m), "tn": int(tn_m), "fn": int(fn_m)},
            "description": "Murni inferensi model host-only tanpa bias path dan tanpa intervensi whitelist"
        }

        # 2. Lapisan Whitelist-Only
        wl_flags = np.array([detector.is_trusted_domain(u) for u in urls])
        preds_wl = np.where(wl_flags, 0, 1)
        probs_wl = np.where(wl_flags, 0.0, 1.0)
        cm_w = confusion_matrix(y_true, preds_wl)
        tn_w, fp_w, fn_w, tp_w = cm_w.ravel()
        whitelist_only_result = {
            "model_name": "Hardened Brand Whitelist",
            "accuracy": round(float(accuracy_score(y_true, preds_wl)), 4),
            "precision": round(float(precision_score(y_true, preds_wl, zero_division=0)), 4),
            "recall": round(float(recall_score(y_true, preds_wl, zero_division=0)), 4),
            "f1_score": round(float(f1_score(y_true, preds_wl, zero_division=0)), 4),
            "roc_auc": round(float(roc_auc_score(y_true, probs_wl)), 4),
            "confusion_matrix": {"tp": int(tp_w), "fp": int(fp_w), "tn": int(tn_w), "fn": int(fn_w)},
            "description": "Murni whitelist brand terverifikasi tanpa model ML"
        }

        # 3. Lapisan Combined System
        probs_comb = np.where(wl_flags, 0.02, probs_ml)
        preds_comb = np.where(wl_flags, 0, preds_ml)
        cm_c = confusion_matrix(y_true, preds_comb)
        tn_c, fp_c, fn_c, tp_c = cm_c.ravel()
        combined_result = {
            "model_name": "AegisAI Integrated Defense",
            "accuracy": round(float(accuracy_score(y_true, preds_comb)), 4),
            "precision": round(float(precision_score(y_true, preds_comb, zero_division=0)), 4),
            "recall": round(float(recall_score(y_true, preds_comb, zero_division=0)), 4),
            "f1_score": round(float(f1_score(y_true, preds_comb, zero_division=0)), 4),
            "roc_auc": round(float(roc_auc_score(y_true, probs_comb)), 4),
            "confusion_matrix": {"tp": int(tp_c), "fp": int(fp_c), "tn": int(tn_c), "fn": int(fn_c)},
            "description": "Sistem terpadu: Hardened Whitelist menimpa domain resmi sah, Model Host-Only menganalisis domain baru"
        }

        # ----------------------------------------------------------------------
        # EVALUASI TINGKAT HOST UNIK (Deduplikasi per Host)
        # ----------------------------------------------------------------------
        df_test["host"] = [extract_host_only(u) for u in urls]
        df_test_host = df_test.drop_duplicates(subset=["host"]).reset_index(drop=True)
        unique_hosts = df_test_host["host"].tolist()
        y_true_host = df_test_host["true_label"].values
        n_hosts = len(df_test_host)
        prevalence_host = float(y_true_host.mean())

        X_test_host = np.array([extract_features_host_only(h) for h in unique_hosts])
        probs_ml_host = model.predict_proba(X_test_host)[:, 1]
        preds_ml_host = (probs_ml_host >= threshold).astype(int)

        # ML-Only (Host)
        cm_mh = confusion_matrix(y_true_host, preds_ml_host)
        tn_mh, fp_mh, fn_mh, tp_mh = cm_mh.ravel()
        ml_only_host_result = {
            "model_name": "Host-Only ML Classifier (Per-Host)",
            "accuracy": round(float(accuracy_score(y_true_host, preds_ml_host)), 4),
            "precision": round(float(precision_score(y_true_host, preds_ml_host, zero_division=0)), 4),
            "recall": round(float(recall_score(y_true_host, preds_ml_host, zero_division=0)), 4),
            "f1_score": round(float(f1_score(y_true_host, preds_ml_host, zero_division=0)), 4),
            "roc_auc": round(float(roc_auc_score(y_true_host, probs_ml_host)), 4),
            "confusion_matrix": {"tp": int(tp_mh), "fp": int(fp_mh), "tn": int(tn_mh), "fn": int(fn_mh)},
            "description": "Inferensi model host-only pada tingkat host unik terdeduplikasi"
        }

        # Whitelist-Only (Host)
        wl_flags_host = np.array([detector.is_trusted_domain(h) for h in unique_hosts])
        preds_wl_host = np.where(wl_flags_host, 0, 1)
        probs_wl_host = np.where(wl_flags_host, 0.0, 1.0)
        cm_wh = confusion_matrix(y_true_host, preds_wl_host)
        tn_wh, fp_wh, fn_wh, tp_wh = cm_wh.ravel()
        whitelist_only_host_result = {
            "model_name": "Hardened Brand Whitelist (Per-Host)",
            "accuracy": round(float(accuracy_score(y_true_host, preds_wl_host)), 4),
            "precision": round(float(precision_score(y_true_host, preds_wl_host, zero_division=0)), 4),
            "recall": round(float(recall_score(y_true_host, preds_wl_host, zero_division=0)), 4),
            "f1_score": round(float(f1_score(y_true_host, preds_wl_host, zero_division=0)), 4),
            "roc_auc": round(float(roc_auc_score(y_true_host, probs_wl_host)), 4),
            "confusion_matrix": {"tp": int(tp_wh), "fp": int(fp_wh), "tn": int(tn_wh), "fn": int(fn_wh)},
            "description": "Whitelist brand terverifikasi pada tingkat host unik terdeduplikasi"
        }

        # Combined System (Host)
        probs_comb_host = np.where(wl_flags_host, 0.02, probs_ml_host)
        preds_comb_host = np.where(wl_flags_host, 0, preds_ml_host)
        cm_ch = confusion_matrix(y_true_host, preds_comb_host)
        tn_ch, fp_ch, fn_ch, tp_ch = cm_ch.ravel()
        combined_host_result = {
            "model_name": "AegisAI Integrated Defense (Per-Host)",
            "accuracy": round(float(accuracy_score(y_true_host, preds_comb_host)), 4),
            "precision": round(float(precision_score(y_true_host, preds_comb_host, zero_division=0)), 4),
            "recall": round(float(recall_score(y_true_host, preds_comb_host, zero_division=0)), 4),
            "f1_score": round(float(f1_score(y_true_host, preds_comb_host, zero_division=0)), 4),
            "roc_auc": round(float(roc_auc_score(y_true_host, probs_comb_host)), 4),
            "confusion_matrix": {"tp": int(tp_ch), "fp": int(fp_ch), "tn": int(tn_ch), "fn": int(fn_ch)},
            "description": "Sistem terpadu dievaluasi pada tingkat host unik terdeduplikasi"
        }

        per_url_decomp = {
            "test_set_metadata": {
                "dataset": "Official Combined Hold-Out Test Split (Level URL)",
                "n": int(n_samples),
                "prevalence": round(float(prevalence), 4),
                "prevalence_pct": round(float(prevalence) * 100, 2)
            },
            "ml_only": ml_only_result,
            "whitelist_only": whitelist_only_result,
            "combined_system": combined_result
        }
        per_host_decomp = {
            "test_set_metadata": {
                "dataset": "Official Combined Hold-Out Test Split (Deduplikasi per Host)",
                "n": int(n_hosts),
                "prevalence": round(float(prevalence_host), 4),
                "prevalence_pct": round(float(prevalence_host) * 100, 2)
            },
            "ml_only": ml_only_host_result,
            "whitelist_only": whitelist_only_host_result,
            "combined_system": combined_host_result
        }

        return {
            "test_set_metadata": per_url_decomp["test_set_metadata"],
            "ml_only": ml_only_result,
            "whitelist_only": whitelist_only_result,
            "combined_system": combined_result,
            "per_url": per_url_decomp,
            "per_host": per_host_decomp
        }
    except Exception as e:
        print(f"[WARN] Evaluasi dekomposisi sistem terhenti: {e}")
        return "belum dievaluasi"

def consolidate_all_metrics():
    """Mengonsolidasikan seluruh hasil eksperimen ke dalam metrics.json untuk API & Frontend."""
    print("\n[KONSOLIDASI] Menggabungkan seluruh metrik ke backend/results/metrics.json...")
    
    # 1. Baca audit dataset
    audit_data = {}
    audit_file = os.path.join(RESULTS_DIR, "dataset_audit.json")
    if os.path.exists(audit_file):
        with open(audit_file, "r", encoding="utf-8") as f:
            audit_data = json.load(f)

    # 2. Baca shortcut evidence
    shortcut_data = {}
    shortcut_file = os.path.join(RESULTS_DIR, "shortcut_evidence.json")
    if os.path.exists(shortcut_file):
        with open(shortcut_file, "r", encoding="utf-8") as f:
            shortcut_data = json.load(f)

    # 3. Baca whitelist audit
    whitelist_data = {}
    wl_file = os.path.join(RESULTS_DIR, "whitelist_audit.json")
    if os.path.exists(wl_file):
        with open(wl_file, "r", encoding="utf-8") as f:
            whitelist_data = json.load(f)

    # 4. Baca matriks eksperimen
    matrix_data = []
    matrix_file = os.path.join(RESULTS_DIR, "experiment_matrix.json")
    if os.path.exists(matrix_file):
        with open(matrix_file, "r", encoding="utf-8") as f:
            matrix_data = json.load(f)

    # 5. Baca model produksi
    prod_data = {}
    prod_file = os.path.join(RESULTS_DIR, "production_model_metrics.json")
    if os.path.exists(prod_file):
        with open(prod_file, "r", encoding="utf-8") as f:
            prod_data = json.load(f)

    # Temukan metrik host-only in-dataset dan cross-dataset untuk ringkasan cepat
    rf_host_cross_iscx = next((m for m in matrix_data if m.get("feature_setting") == "Host-Only (19 Fitur)" and m.get("model") == "Random Forest" and m.get("scenario") == "Cross PhiUSIIL -> ISCX"), None)
    rf_orig_cross_iscx = next((m for m in matrix_data if m.get("feature_setting") == "Original (34 Fitur)" and m.get("model") == "Random Forest" and m.get("scenario") == "Cross PhiUSIIL -> ISCX"), None)

    # Hitung system decomposition secara dinamis pada set uji yang sama
    sys_decomp = compute_system_decomposition_dynamically(TEST_SPLIT_PATH, MODEL_PATH)

    # Periksa ukuran test set nyata dari file
    test_set_size = 0
    if os.path.exists(TEST_SPLIT_PATH):
        try:
            with open(TEST_SPLIT_PATH, "r", encoding="utf-8") as f:
                test_set_size = max(0, sum(1 for _ in f) - 1)
        except Exception:
            test_set_size = 0

    consolidated = {
        "evaluation_timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "best_model": prod_data.get("production_model", {}).get("model_name", "Random Forest (Host-Only Defensive AI)"),
        "best_model_chosen_by": "Leave-One-Dataset-Out (LODO) & GroupKFold CV per Registered Domain",
        "dataset_name": "Combined Benchmark: PhiUSIIL (UCI ID 967) + ISCX-URL2016 (UNB CIC)",
        "dataset_size_deduplicated": prod_data.get("production_model", {}).get("total_dataset_hosts") or (prod_data.get("production_model", {}).get("total_training_hosts", 0) + test_set_size),
        "split": {
            "stratified_80_20": {
                "train": prod_data.get("production_model", {}).get("total_training_hosts", 0),
                "test": test_set_size,
                "random_state": 42
            }
        },
        "production_model_metadata": prod_data.get("production_model", {}),
        "third_source_evaluation": prod_data.get("third_source_evaluation"),
        "shortcut_evidence": shortcut_data,
        "dataset_audit": audit_data,
        "whitelist_audit": whitelist_data,
        "experiment_matrix": matrix_data,
        "key_findings": {
            "shortcut_regex_phiusiil_f1": shortcut_data.get("PhiUSIIL", {}).get("regex_baseline", {}).get("f1_score"),
            "shortcut_regex_iscx_f1": shortcut_data.get("ISCX-URL2016", {}).get("regex_baseline", {}).get("f1_score"),
            "original_features_cross_auc": rf_orig_cross_iscx.get("roc_auc") if rf_orig_cross_iscx else None,
            "host_only_cross_auc": rf_host_cross_iscx.get("roc_auc") if rf_host_cross_iscx else None,
            "whitelist_phishing_bypass_reduction_pct": whitelist_data.get("phishing_bypass_audit", {}).get("combined", {}).get("security_improvement_pct")
        },
        "system_decomposition": sys_decomp
    }

    with open(CONSOLIDATED_METRICS_PATH, "w", encoding="utf-8") as f:
        json.dump(consolidated, f, indent=2)

    print(f"✅ Konsolidasi selesai. Berkas siap di: {CONSOLIDATED_METRICS_PATH}")

def main():
    start_time = time.time()
    print("=" * 80)
    print("🚀 AEGIS DEFENSIVE AI: RUN ALL EXPERIMENTS PIPELINE")
    print(f"Dimulai pada: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)

    # Langkah 1: Audit Dataset
    print("\n>>> [TAHAP 1/6] AUDIT DATASET & DETEKSI BIAS STRUKTURAL")
    run_audit()

    # Langkah 2: Bukti Shortcut Learning (Regex & Decision Tree)
    print("\n>>> [TAHAP 2/6] BUKTI EMPIRIS SHORTCUT LEARNING")
    run_shortcut_analysis()

    # Langkah 3: Unduh & Validasi Sumber Ketiga (Bebas Leakage Domain Latih)
    print("\n>>> [TAHAP 3/6] PENGUNDUHAN SUMBER KETIGA (OPENPHISH + TRANCO)")
    attempt_download_third_source()

    # Langkah 4: Audit Keamanan Whitelist Sebelum vs Sesudah
    print("\n>>> [TAHAP 4/6] AUDIT KEAMANAN WHITELIST (SEBELUM VS SESUDAH)")
    run_whitelist_audit()

    # Langkah 5: Matriks Eksperimen 3 Setelan Fitur x 4 Skenario x 2 Model + Bootstrap
    print("\n>>> [TAHAP 5/6] MATRIKS EKSPERIMEN 3 SETELAN FITUR x 4 SKENARIO x 2 MODEL + BOOTSTRAP")
    run_full_experiment_matrix()

    # Langkah 6: Pelatihan Model Produksi Host-Only & Regenerasi Seluruh Artefak Evaluasi
    print("\n>>> [TAHAP 6/6] PELATIHAN MODEL PRODUKSI HOST-ONLY & REGENERASI ARTEFAK")
    train_host_only_production_model()

    # Konsolidasi Seluruh Metrik
    consolidate_all_metrics()

    elapsed = time.time() - start_time
    print("\n" + "=" * 80)
    print(f"🎉 SELURUH PIPELINE SELESAI DALAM {elapsed:.2f} DETIK!")
    print("=" * 80)

if __name__ == "__main__":
    main()
