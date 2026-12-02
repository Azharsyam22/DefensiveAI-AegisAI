"""
Script: backend/ml/experiment_matrix.py
Deskripsi: Matriks eksperimen lengkap untuk membuktikan hipotesis shortcut learning:
- Tiga Setelan Fitur:
  (a) Asli (34 fitur leksikal)
  (b) Ternormalisasi (32 fitur, tanpa is_https dan char_continuation_rate)
  (c) Host-Only (19 fitur murni domain/host tanpa fitur path/query)
- Empat Skenario:
  1. In-dataset PhiUSIIL
  2. In-dataset ISCX-URL2016
  3. Lintas PhiUSIIL -> ISCX-URL2016
  4. Lintas ISCX-URL2016 -> PhiUSIIL
- Dua Arsitektur Model:
  1. Random Forest (RF)
  2. HistGradientBoosting (HGB)
- Disiplin Evaluasi Ilmiah:
  - Pembagian Train/Test menggunakan GroupShuffleSplit per registered domain (PSL lengkap)
    sehingga tidak ada domain terdaftar yang sama di latih dan uji (Zero Domain Leakage).
  - Interval Kepercayaan 95% memakai Cluster Bootstrap per registered domain (200 resample).
Menyimpan hasil ke:
  - backend/results/experiment_matrix.json
  - backend/results/experiment_matrix.csv
"""

import os
import sys
import time
import json
import tldextract
import numpy as np
import pandas as pd
from datetime import datetime
from sklearn.model_selection import GroupShuffleSplit
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.metrics import (
    roc_auc_score, f1_score, precision_score, recall_score,
    accuracy_score, roc_curve
)

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from backend.ml.normalization import normalize_url, extract_host_only
from backend.ml.features import (
    extract_features_original, extract_features_normalized, extract_features_host_only,
    FEATURE_NAMES_ORIGINAL, FEATURE_NAMES_NORMALIZED, FEATURE_NAMES_HOST_ONLY
)

DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))
RESULTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "results"))
PHIUSIIL_PATH = os.path.join(DATA_DIR, "PhiUSIIL_Phishing_URL_Dataset.csv")
ISCX_PATH = os.path.join(DATA_DIR, "ISCX_URL2016.csv")
MATRIX_JSON_PATH = os.path.join(RESULTS_DIR, "experiment_matrix.json")
MATRIX_CSV_PATH = os.path.join(RESULTS_DIR, "experiment_matrix.csv")

EXTRACTOR = tldextract.TLDExtract(include_psl_private_domains=True)

def get_registered_domain(host: str) -> str:
    """Mengekstrak domain terdaftar (registered domain) berdasarkan Public Suffix List lengkap."""
    ext = EXTRACTOR(f"http://{host}")
    reg = (getattr(ext, 'top_domain_under_public_suffix', None) or ext.domain).lower()
    return reg if reg else host

def compute_recall_at_fpr(y_true: np.ndarray, y_score: np.ndarray, target_fpr: float = 0.001) -> float:
    """Menghitung True Positive Rate (Recall) maksimum pada FPR <= target_fpr."""
    if len(np.unique(y_true)) < 2:
        return 0.0
    fpr, tpr, thresholds = roc_curve(y_true, y_score)
    valid_tpr = tpr[fpr <= target_fpr]
    if len(valid_tpr) == 0:
        return 0.0
    return float(np.max(valid_tpr))

def run_cluster_bootstrap_ci(y_true: np.ndarray, y_score: np.ndarray, clusters: np.ndarray, n_bootstraps: int = 200, random_state: int = 42) -> dict:
    """Menghitung 95% Confidence Interval untuk ROC-AUC dan Recall @ FPR 0.1% via Cluster Bootstrap per registered domain."""
    rng = np.random.RandomState(random_state)
    unique_clusters, cluster_inverse = np.unique(clusters, return_inverse=True)
    n_clusters = len(unique_clusters)
    cluster_indices = [np.where(cluster_inverse == c)[0] for c in range(n_clusters)]

    auc_scores = []
    rec_fpr01_scores = []

    for _ in range(n_bootstraps):
        sampled_c = rng.randint(0, n_clusters, n_clusters)
        idx = np.concatenate([cluster_indices[c] for c in sampled_c])
        b_true = y_true[idx]
        b_score = y_score[idx]

        if len(np.unique(b_true)) < 2:
            continue

        b_auc = roc_auc_score(b_true, b_score)
        b_rec_fpr01 = compute_recall_at_fpr(b_true, b_score, 0.001)

        auc_scores.append(b_auc)
        rec_fpr01_scores.append(b_rec_fpr01)

    if not auc_scores:
        return {
            "auc_ci_lower": 0.0, "auc_ci_upper": 0.0,
            "recall_fpr01_ci_lower": 0.0, "recall_fpr01_ci_upper": 0.0
        }

    return {
        "auc_ci_lower": round(float(np.percentile(auc_scores, 2.5)), 4),
        "auc_ci_upper": round(float(np.percentile(auc_scores, 97.5)), 4),
        "recall_fpr01_ci_lower": round(float(np.percentile(rec_fpr01_scores, 2.5)), 4),
        "recall_fpr01_ci_upper": round(float(np.percentile(rec_fpr01_scores, 97.5)), 4)
    }

def run_full_experiment_matrix():
    os.makedirs(RESULTS_DIR, exist_ok=True)
    print("\n" + "=" * 80)
    print("🔬 MENJALANKAN MATRIKS EKSPERIMEN 3 FITUR x 4 SKENARIO x 2 MODEL")
    print("   DENGAN GROUP-SHUFFLE-SPLIT & CLUSTER BOOTSTRAP 95% CI (200 RESAMPLE)")
    print("=" * 80)

    # 1. Memuat dan membersihkan Dataset PhiUSIIL
    print("[1/5] Memuat Dataset PhiUSIIL & ekstraksi registered domain...")
    df_phi = pd.read_csv(PHIUSIIL_PATH, usecols=['URL', 'label'], low_memory=False)
    df_phi['target'] = (df_phi['label'] == 0).astype(int)  # 1: Phishing, 0: Legitimate
    df_phi['norm'] = df_phi['URL'].astype(str).apply(normalize_url)
    df_phi = df_phi[df_phi['norm'] != ""].drop_duplicates(subset=['norm']).reset_index(drop=True)
    df_phi['host'] = df_phi['norm'].apply(extract_host_only)
    df_phi['reg_domain'] = df_phi['host'].apply(get_registered_domain)
    df_phi['source'] = 'PhiUSIIL'

    # 2. Memuat dan membersihkan Dataset ISCX
    print("[2/5] Memuat Dataset ISCX-URL2016 & ekstraksi registered domain...")
    df_iscx = pd.read_csv(ISCX_PATH, usecols=['URL', 'label'], low_memory=False)
    df_iscx['target'] = df_iscx['label'].astype(int)
    df_iscx['norm'] = df_iscx['URL'].astype(str).apply(normalize_url)
    df_iscx = df_iscx[df_iscx['norm'] != ""].drop_duplicates(subset=['norm']).reset_index(drop=True)
    df_iscx['host'] = df_iscx['norm'].apply(extract_host_only)
    df_iscx['reg_domain'] = df_iscx['host'].apply(get_registered_domain)
    df_iscx['source'] = 'ISCX'

    # 3. Pembagian GroupShuffleSplit Terpadu per Registered Domain
    print("[3/5] Melakukan GroupShuffleSplit per registered domain (Zero Domain Overlap)...")
    df_all_domains = pd.concat([
        pd.DataFrame({'reg_domain': df_phi['reg_domain'], 'target': df_phi['target']}),
        pd.DataFrame({'reg_domain': df_iscx['reg_domain'], 'target': df_iscx['target']})
    ], ignore_index=True)

    gss = GroupShuffleSplit(n_splits=1, test_size=0.20, random_state=42)
    train_idx, test_idx = next(gss.split(df_all_domains, df_all_domains['target'], groups=df_all_domains['reg_domain']))
    train_domains = set(df_all_domains.iloc[train_idx]['reg_domain'])
    test_domains = set(df_all_domains.iloc[test_idx]['reg_domain'])

    assert len(train_domains.intersection(test_domains)) == 0, "Error: Terdeteksi kebocoran domain antara train dan test!"

    train_phi = df_phi[df_phi['reg_domain'].isin(train_domains)].reset_index(drop=True)
    test_phi = df_phi[df_phi['reg_domain'].isin(test_domains)].reset_index(drop=True)

    train_iscx = df_iscx[df_iscx['reg_domain'].isin(train_domains)].reset_index(drop=True)
    test_iscx = df_iscx[df_iscx['reg_domain'].isin(test_domains)].reset_index(drop=True)

    print(f"  -> PhiUSIIL Split: Train = {len(train_phi):,} URLs, Test = {len(test_phi):,} URLs")
    print(f"  -> ISCX Split    : Train = {len(train_iscx):,} URLs, Test = {len(test_iscx):,} URLs")
    print(f"  -> Domain Overlap: Exactly {len(train_domains.intersection(test_domains))} domains.")

    # Definisi 3 Setelan Fitur
    feature_configs = [
        ("Original (34 Fitur)", extract_features_original, FEATURE_NAMES_ORIGINAL),
        ("Normalized (32 Fitur)", extract_features_normalized, FEATURE_NAMES_NORMALIZED),
        ("Host-Only (19 Fitur)", extract_features_host_only, FEATURE_NAMES_HOST_ONLY)
    ]

    all_matrix_results = []

    # Loop 3 Konfigurasi Fitur
    for feat_name, feat_func, feat_names_list in feature_configs:
        print(f"\n[4/5] Mengekstrak Matriks Fitur untuk: {feat_name} ({len(feat_names_list)} dimensi)...")
        start_ext = time.time()

        X_train_phi = np.array([feat_func(u) for u in train_phi['URL']])
        y_train_phi = train_phi['target'].values
        X_test_phi = np.array([feat_func(u) for u in test_phi['URL']])
        y_test_phi = test_phi['target'].values

        X_train_iscx = np.array([feat_func(u) for u in train_iscx['URL']])
        y_train_iscx = train_iscx['target'].values
        X_test_iscx = np.array([feat_func(u) for u in test_iscx['URL']])
        y_test_iscx = test_iscx['target'].values

        print(f"  -> Ekstraksi selesai dalam {time.time() - start_ext:.2f} detik.")

        clusters_phi = test_phi['reg_domain'].values
        clusters_iscx = test_iscx['reg_domain'].values

        # 4 Skenario Evaluasi
        scenarios = [
            ("In-Dataset PhiUSIIL", X_train_phi, y_train_phi, X_test_phi, y_test_phi, clusters_phi, "PhiUSIIL", "PhiUSIIL"),
            ("In-Dataset ISCX", X_train_iscx, y_train_iscx, X_test_iscx, y_test_iscx, clusters_iscx, "ISCX", "ISCX"),
            ("Cross PhiUSIIL -> ISCX", X_train_phi, y_train_phi, X_test_iscx, y_test_iscx, clusters_iscx, "PhiUSIIL", "ISCX"),
            ("Cross ISCX -> PhiUSIIL", X_train_iscx, y_train_iscx, X_test_phi, y_test_phi, clusters_phi, "ISCX", "PhiUSIIL")
        ]

        # 2 Arsitektur Model
        models = [
            ("Random Forest", RandomForestClassifier(n_estimators=100, max_depth=15, min_samples_split=5, n_jobs=-1, random_state=42)),
            ("HistGradientBoosting", HistGradientBoostingClassifier(max_iter=100, max_depth=10, random_state=42))
        ]

        for sc_name, X_tr, y_tr, X_te, y_te, te_clusters, tr_src, te_src in scenarios:
            for m_name, model_inst in models:
                print(f"  * Fitting [{feat_name}] [{m_name}] pada [{sc_name}]...")
                model_inst.fit(X_tr, y_tr)

                y_prob = model_inst.predict_proba(X_te)[:, 1]
                y_pred = (y_prob >= 0.5).astype(int)

                auc_val = float(roc_auc_score(y_te, y_prob))
                rec_fpr01_val = compute_recall_at_fpr(y_te, y_prob, 0.001)
                f1_val = float(f1_score(y_te, y_pred, zero_division=0))
                prec_val = float(precision_score(y_te, y_pred, zero_division=0))
                rec_val = float(recall_score(y_te, y_pred, zero_division=0))
                acc_val = float(accuracy_score(y_te, y_pred))

                # Cluster Bootstrap 200 resamples per registered domain
                boot_ci = run_cluster_bootstrap_ci(y_te, y_prob, te_clusters, n_bootstraps=200, random_state=42)

                res_entry = {
                    "feature_setting": feat_name,
                    "features_count": len(feat_names_list),
                    "scenario": sc_name,
                    "train_source": tr_src,
                    "test_source": te_src,
                    "model": m_name,
                    "roc_auc": round(auc_val, 4),
                    "auc_ci_95": f"[{boot_ci['auc_ci_lower']:.4f}, {boot_ci['auc_ci_upper']:.4f}]",
                    "auc_ci_lower": boot_ci['auc_ci_lower'],
                    "auc_ci_upper": boot_ci['auc_ci_upper'],
                    "recall_at_fpr_0_1pct": round(rec_fpr01_val, 4),
                    "recall_fpr01_ci_95": f"[{boot_ci['recall_fpr01_ci_lower']:.4f}, {boot_ci['recall_fpr01_ci_upper']:.4f}]",
                    "recall_fpr01_ci_lower": boot_ci['recall_fpr01_ci_lower'],
                    "recall_fpr01_ci_upper": boot_ci['recall_fpr01_ci_upper'],
                    "f1_score": round(f1_val, 4),
                    "precision": round(prec_val, 4),
                    "recall": round(rec_val, 4),
                    "accuracy": round(acc_val, 4)
                }
                all_matrix_results.append(res_entry)
                print(f"    -> AUC: {auc_val:.4f} {res_entry['auc_ci_95']} | Rec@FPR0.1%: {rec_fpr01_val:.4f} {res_entry['recall_fpr01_ci_95']} | F1: {f1_val:.4f}")

    # Simpan hasil ke JSON dan CSV
    with open(MATRIX_JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(all_matrix_results, f, indent=2)

    df_out = pd.DataFrame(all_matrix_results)
    df_out.to_csv(MATRIX_CSV_PATH, index=False)

    print("\n" + "=" * 80)
    print(f"✅ Matriks Eksperimen Berhasil Disimpan ({len(all_matrix_results)} kombinasi):")
    print(f"   - {MATRIX_JSON_PATH}")
    print(f"   - {MATRIX_CSV_PATH}")
    print("=" * 80)

    return all_matrix_results

if __name__ == "__main__":
    run_full_experiment_matrix()
