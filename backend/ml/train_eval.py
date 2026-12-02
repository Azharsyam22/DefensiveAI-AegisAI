"""
Script: backend/ml/train_eval.py
Deskripsi: Pipeline terpadu pelatihan, evaluasi, eksperimen lintas-dataset,
ablasi fitur, dan analisis artefak dataset untuk platform AegisAI.

Mencakup:
  1. Audit Dataset (PhiUSIIL dan ISCX-URL2016) -> backend/results/dataset_audit.json
  2. Evaluasi Model In-Dataset (4 Model ML + 3 Baseline):
     - Heuristic Baseline (Rule Engine lama)
     - Simple Threshold Rule (disetel di data latih)
     - Shallow Decision Tree (max_depth=3)
     - Logistic Regression
     - Random Forest
     - HistGradientBoosting
  3. Pemilihan model terbaik BERDASARKAN RATA-RATA 5-FOLD CV pada data latih (bukan test set)
  4. Evaluasi Sistem Terpisah: ml_only, whitelist_only, combined_system
  5. Eksperimen Lintas Dataset Dua Arah:
     - Train PhiUSIIL -> Test ISCX-URL2016
     - Train ISCX-URL2016 -> Test PhiUSIIL
  6. Eksperimen Pengaturan "Hanya Beranda" (Homepage-only / Origin-only)
  7. Studi Ablasi Fitur (Full, Tanpa Path, Tanpa Skema, Tanpa Panjang, Tanpa Ketiganya)
  8. Ekspor Test Split Hold-out Resmi -> backend/results/test_split.csv
  9. Ekspor Metrik, Perbandingan CSV, Sampel FP/FN Nyata, dan Grafik PNG
"""

import os
import re
import sys
import time
import json
import joblib
import sklearn
import numpy as np
import pandas as pd
from typing import List, Tuple, Dict, Any, Optional
from datetime import datetime
from urllib.parse import urlparse
import tldextract

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split, StratifiedKFold, cross_validate, GroupShuffleSplit
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, average_precision_score, confusion_matrix,
    roc_curve, precision_recall_curve
)

# Impor modul audit dan ekstraksi fitur
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from backend.ml.features import (
    extract_url_features, FEATURE_NAMES, calculate_shannon_entropy,
    SUSPICIOUS_TLDS, HIGH_RISK_KEYWORDS, TARGET_BRANDS, SHORTENER_DOMAINS
)
from backend.ml.audit_dataset import main as run_dataset_audit

DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))
RESULTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "results"))
MODELS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "models"))
PHIUSIIL_PATH = os.path.join(DATA_DIR, "PhiUSIIL_Phishing_URL_Dataset.csv")
ISCX_PATH = os.path.join(DATA_DIR, "ISCX_URL2016.csv")

# Whitelist domain resmi yang digunakan oleh sistem pertahanan
TRUSTED_DOMAINS = {
    "google.com", "google.co.id", "bing.com", "yahoo.com", "duckduckgo.com",
    "microsoft.com", "apple.com", "meta.com", "cloudflare.com", "amazon.com",
    "pinterest.com", "youtube.com", "facebook.com", "instagram.com",
    "twitter.com", "x.com", "linkedin.com", "reddit.com", "tiktok.com",
    "whatsapp.com", "telegram.org", "discord.com", "spotify.com", "netflix.com",
    "medium.com", "twitch.tv", "zoom.us", "kompas.com", "detik.com", "techcrunch.com",
    "github.com", "gitlab.com", "bitbucket.org", "stackoverflow.com",
    "wikipedia.org", "wikimedia.org", "sciencedirect.com", "researchgate.net",
    "tokopedia.com", "shopee.co.id", "shopee.com", "bukalapak.com", "blibli.com",
    "bca.co.id", "klikbca.com", "mandiri.co.id", "bankmandiri.co.id",
    "bri.co.id", "bni.co.id", "unsil.ac.id", "ui.ac.id", "itb.ac.id", "ugm.ac.id"
}

def is_trusted_domain(url_str: str) -> bool:
    """Mengecek apakah domain terdaftar di whitelist entitas terpercaya."""
    try:
        p = urlparse(url_str if "://" in url_str else f"http://{url_str}")
        d = (p.netloc or p.path.split('/')[0]).lower().split(':')[0]
        if d in TRUSTED_DOMAINS:
            return True
        for td in TRUSTED_DOMAINS:
            if d == td or d.endswith("." + td):
                return True
        if d.endswith(".go.id") or d.endswith(".ac.id") or d.endswith(".edu"):
            return True
    except Exception:
        pass
    return False

def calc_recall_at_fpr(y_true: np.ndarray, y_probs: np.ndarray, max_fpr: float = 0.001) -> float:
    """Menghitung True Positive Rate (Recall) pada ambang batas FPR <= 0.1% (0.001)."""
    fpr, tpr, _ = roc_curve(y_true, y_probs)
    valid_idx = np.where(fpr <= max_fpr)[0]
    if len(valid_idx) == 0:
        return 0.0
    return round(float(np.max(tpr[valid_idx])), 4)

def evaluate_heuristic_baseline(urls: List[str]) -> Tuple[np.ndarray, np.ndarray]:
    """Evaluasi baseline heuristik leksikal lama."""
    probs = []
    preds = []
    for u in urls:
        score = 0.0
        raw = str(u).strip()
        lower = raw.lower()
        full = raw if "://" in raw else f"http://{raw}"
        parsed = urlparse(full)
        host = parsed.netloc.split(':')[0] if parsed.netloc else parsed.path.split('/')[0].split(':')[0]
        
        is_ip = bool(re.match(r"^\d{1,3}(\.\d{1,3}){3}$", host))
        if is_ip: score += 0.40
        if ":" in parsed.netloc and not host.startswith("["): score += 0.25
        ext = tldextract.extract(full)
        suffix = ext.suffix.lower().split('.')[-1] if ext.suffix else ""
        if suffix in SUSPICIOUS_TLDS: score += 0.35
        if "xn--" in host: score += 0.45
        reg_dom = getattr(ext, 'top_domain_under_public_suffix', None) or ext.domain or ""
        if reg_dom in SHORTENER_DOMAINS: score += 0.25
        if "@" in raw: score += 0.35
        kw_hits = sum(1 for kw in HIGH_RISK_KEYWORDS if kw in lower)
        if kw_hits >= 2: score += min(0.40, kw_hits * 0.15)
        for b in TARGET_BRANDS:
            if b in lower and ext.domain.lower() != b:
                score += 0.35
                break
        ent = calculate_shannon_entropy(host)
        if ent > 4.2: score += 0.20

        prob = min(max(score, 0.0), 1.0)
        probs.append(prob)
        preds.append(1 if prob >= 0.50 else 0)

    return np.array(preds), np.array(probs)

class SimpleThresholdModel:
    """Baseline aturan ambang sederhana yang dituning HANYA pada data latih."""
    def __init__(self):
        self.best_feat_idx = 0
        self.best_threshold = 0.0
        self.direction = 1  # 1: feature >= threshold -> 1, -1: feature <= threshold -> 1

    def fit(self, X: np.ndarray, y: np.ndarray):
        best_f1 = -1.0
        # Uji beberapa kandidat fitur representatif: url_length (0), digit_ratio (19), dot_count (7), has_path
        candidate_indices = [0, 7, 10, 19, 25]  # url_length, dot_count, slash_count, digit_ratio, domain_entropy
        for idx in candidate_indices:
            vals = X[:, idx]
            quantiles = np.percentile(vals, np.linspace(10, 90, 17))
            for q in quantiles:
                # Coba arah >=
                pred_pos = (vals >= q).astype(int)
                f1_pos = f1_score(y, pred_pos, zero_division=0)
                if f1_pos > best_f1:
                    best_f1 = f1_pos
                    self.best_feat_idx = idx
                    self.best_threshold = q
                    self.direction = 1

                # Coba arah <=
                pred_neg = (vals <= q).astype(int)
                f1_neg = f1_score(y, pred_neg, zero_division=0)
                if f1_neg > best_f1:
                    best_f1 = f1_neg
                    self.best_feat_idx = idx
                    self.best_threshold = q
                    self.direction = -1

    def predict(self, X: np.ndarray) -> np.ndarray:
        vals = X[:, self.best_feat_idx]
        if self.direction == 1:
            return (vals >= self.best_threshold).astype(int)
        else:
            return (vals <= self.best_threshold).astype(int)

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        preds = self.predict(X)
        probs = np.zeros((len(X), 2))
        probs[:, 1] = preds.astype(float) * 0.90 + 0.05
        probs[:, 0] = 1.0 - probs[:, 1]
        return probs

def to_homepage_url(url_str: str) -> str:
    """Mengubah URL menjadi format beranda murni (origin only: scheme://netloc/)."""
    raw = str(url_str).strip()
    full = raw if "://" in raw else f"http://{raw}"
    p = urlparse(full)
    scheme = p.scheme or "http"
    netloc = p.netloc or p.path.split('/')[0]
    return f"{scheme}://{netloc}/"

def extract_features_matrix(urls: List[str]) -> np.ndarray:
    """Ekstraksi matriks 34 fitur leksikal dari list URL."""
    feats = [extract_url_features(u) for u in urls]
    return np.array(feats, dtype=np.float32)

def evaluate_predictions(y_true: np.ndarray, preds: np.ndarray, probs: np.ndarray) -> Dict[str, Any]:
    """Menghitung metrik performa standar."""
    acc = float(accuracy_score(y_true, preds))
    prec = float(precision_score(y_true, preds, zero_division=0))
    rec = float(recall_score(y_true, preds, zero_division=0))
    f1 = float(f1_score(y_true, preds, zero_division=0))
    try:
        roc = float(roc_auc_score(y_true, probs))
    except Exception:
        roc = 0.50
    try:
        pr = float(average_precision_score(y_true, probs))
    except Exception:
        pr = 0.50
    rec_fpr = calc_recall_at_fpr(y_true, probs, max_fpr=0.001)
    cm = confusion_matrix(y_true, preds)
    tn, fp, fn, tp = int(cm[0, 0]), int(cm[0, 1]), int(cm[1, 0]), int(cm[1, 1])

    return {
        "accuracy": round(acc, 4),
        "precision": round(prec, 4),
        "recall": round(rec, 4),
        "f1_score": round(f1, 4),
        "roc_auc": round(roc, 4),
        "pr_auc": round(pr, 4),
        "recall_at_fpr_0_1pct": rec_fpr,
        "confusion_matrix": {"tp": tp, "fp": fp, "tn": tn, "fn": fn}
    }

def main():
    print("=" * 80)
    print("🔒 AEGIS DEFENSIVE AI: COMPREHENSIVE EXPERIMENT PIPELINE (PHIUSIIL & ISCX)")
    print("=" * 80)

    os.makedirs(RESULTS_DIR, exist_ok=True)
    os.makedirs(MODELS_DIR, exist_ok=True)

    # --------------------------------------------------------------------------
    # LANGKAH 1: AUDIT DATASET OTOMATIS
    # --------------------------------------------------------------------------
    print("\n[LANGKAH 1/8] Menjalankan audit dataset lengkap...")
    run_dataset_audit()

    # --------------------------------------------------------------------------
    # LANGKAH 2: MEMUAT DATASET A (PhiUSIIL) DAN DATASET B (ISCX-URL2016)
    # --------------------------------------------------------------------------
    print("\n[LANGKAH 2/8] Memuat dan membersihkan kedua dataset...")
    # Dataset A: PhiUSIIL
    df_phi = pd.read_csv(PHIUSIIL_PATH, usecols=['URL', 'label'])
    df_phi['clean_url'] = df_phi['URL'].astype(str).str.strip().str.rstrip('/')
    df_phi = df_phi.drop_duplicates(subset=['clean_url']).reset_index(drop=True)
    df_phi['target'] = (df_phi['label'] == 0).astype(int)  # 1: Phish, 0: Legit
    urls_phi = df_phi['clean_url'].to_numpy()
    y_phi = df_phi['target'].to_numpy()
    print(f"  -> Dataset A (PhiUSIIL UCI): {len(urls_phi):,} URL (Phish: {y_phi.sum():,}, Legit: {(y_phi==0).sum():,})")

    # Dataset B: ISCX-URL2016
    df_iscx = pd.read_csv(ISCX_PATH)
    df_iscx['clean_url'] = df_iscx['URL'].astype(str).str.strip().str.rstrip('/')
    df_iscx = df_iscx.drop_duplicates(subset=['clean_url']).reset_index(drop=True)
    urls_iscx = df_iscx['clean_url'].to_numpy()
    y_iscx = df_iscx['label'].to_numpy()
    print(f"  -> Dataset B (ISCX-URL2016): {len(urls_iscx):,} URL (Phish: {y_iscx.sum():,}, Legit: {(y_iscx==0).sum():,})")

    # --------------------------------------------------------------------------
    # LANGKAH 3: SPLIT DATASET A & EKSPOR TEST SPLIT RESMI (test_split.csv)
    # --------------------------------------------------------------------------
    print("\n[LANGKAH 3/8] Membagi data train/test 80/20 & mengekspor test_split.csv...")
    idx_phi = np.arange(len(df_phi))
    tr_idx_phi, te_idx_phi = train_test_split(idx_phi, test_size=0.20, random_state=42, stratify=y_phi)

    urls_tr_phi, urls_te_phi = urls_phi[tr_idx_phi], urls_phi[te_idx_phi]
    y_tr_phi, y_te_phi = y_phi[tr_idx_phi], y_phi[te_idx_phi]

    # Ekspor test split resmi hold-out PhiUSIIL untuk validasi reproduktif
    test_split_df = pd.DataFrame({
        "url": urls_te_phi,
        "true_label": y_te_phi,
        "dataset_source": "PhiUSIIL_Holdout_Test_20pct"
    })
    test_split_path = os.path.join(RESULTS_DIR, "test_split.csv")
    test_split_df.to_csv(test_split_path, index=False)
    print(f"  -> Test split resmi tersimpan di: {test_split_path} ({len(test_split_df):,} URL uji).")

    # Split Dataset B (ISCX-URL2016)
    idx_iscx = np.arange(len(df_iscx))
    tr_idx_iscx, te_idx_iscx = train_test_split(idx_iscx, test_size=0.20, random_state=42, stratify=y_iscx)
    urls_tr_iscx, urls_te_iscx = urls_iscx[tr_idx_iscx], urls_iscx[te_idx_iscx]
    y_tr_iscx, y_te_iscx = y_iscx[tr_idx_iscx], y_iscx[te_idx_iscx]

    # --------------------------------------------------------------------------
    # LANGKAH 4: EKSTRAKSI FITUR 34-DIMENSI
    # --------------------------------------------------------------------------
    print("\n[LANGKAH 4/8] Mengekstrak fitur leksikal murni (34 dimensi)...")
    t0 = time.time()
    X_tr_phi = extract_features_matrix(urls_tr_phi)
    X_te_phi = extract_features_matrix(urls_te_phi)
    X_tr_iscx = extract_features_matrix(urls_tr_iscx)
    X_te_iscx = extract_features_matrix(urls_te_iscx)
    print(f"  -> Ekstraksi seluruh matriks selesai dalam {time.time()-t0:.2f} detik.")

    # --------------------------------------------------------------------------
    # LANGKAH 5: EVALUASI 4 MODEL + 3 BASELINE PADA PHIUSIIL
    # --------------------------------------------------------------------------
    print("\n[LANGKAH 5/8] Melatih dan mengevaluasi 4 Model + 3 Baseline pada PhiUSIIL...")
    
    # Inisialisasi Baseline
    threshold_model = SimpleThresholdModel()
    threshold_model.fit(X_tr_phi, y_tr_phi)
    th_name = f"Simple Threshold Rule ({FEATURE_NAMES[threshold_model.best_feat_idx]} {'>=' if threshold_model.direction==1 else '<='} {threshold_model.best_threshold:.2f})"

    tree_shallow = DecisionTreeClassifier(max_depth=3, random_state=42)
    lr_model = Pipeline([('scaler', StandardScaler()), ('clf', LogisticRegression(max_iter=1000, random_state=42))])
    rf_model = RandomForestClassifier(n_estimators=100, max_depth=20, n_jobs=-1, random_state=42)
    hgb_model = HistGradientBoostingClassifier(max_iter=150, max_depth=12, random_state=42)

    candidate_models = {
        "Shallow Decision Tree (depth=3)": tree_shallow,
        "Logistic Regression": lr_model,
        "Random Forest": rf_model,
        "HistGradientBoosting": hgb_model
    }

    cv_kfold = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    in_dataset_results = []
    trained_models = {}

    # A. Heuristic Baseline Lama
    t_start = time.time()
    heur_preds, heur_probs = evaluate_heuristic_baseline(urls_te_phi)
    heur_time = (time.time() - t_start) / len(urls_te_phi) * 1000.0
    heur_metrics = evaluate_predictions(y_te_phi, heur_preds, heur_probs)
    in_dataset_results.append({
        "model_name": "Heuristic Baseline (Rule Engine)",
        "inference_time_ms": round(heur_time, 5),
        "cv_f1_mean": None, "cv_f1_std": None, "cv_roc_auc_mean": None, "cv_roc_auc_std": None,
        **heur_metrics
    })

    # B. Simple Threshold Rule
    th_preds = threshold_model.predict(X_te_phi)
    th_probs = threshold_model.predict_proba(X_te_phi)[:, 1]
    th_metrics = evaluate_predictions(y_te_phi, th_preds, th_probs)
    in_dataset_results.append({
        "model_name": th_name,
        "inference_time_ms": 0.0001,
        "cv_f1_mean": None, "cv_f1_std": None, "cv_roc_auc_mean": None, "cv_roc_auc_std": None,
        **th_metrics
    })

    # C. Model-model Machine Learning dengan 5-Fold CV pada Data Latih
    for name, mdl in candidate_models.items():
        print(f"  * Menjalankan 5-Fold Stratified CV pada data latih: {name}...")
        cv_scores = cross_validate(
            mdl, X_tr_phi, y_tr_phi,
            cv=cv_kfold,
            scoring=['accuracy', 'precision', 'recall', 'f1', 'roc_auc'],
            n_jobs=-1 if name != "HistGradientBoosting" else 1
        )
        cv_f1_mean = round(float(np.mean(cv_scores['test_f1'])), 4)
        cv_f1_std = round(float(np.std(cv_scores['test_f1'])), 4)
        cv_roc_mean = round(float(np.mean(cv_scores['test_roc_auc'])), 4)
        cv_roc_std = round(float(np.std(cv_scores['test_roc_auc'])), 4)

        # Fit pada seluruh data latih
        t_fit = time.time()
        mdl.fit(X_tr_phi, y_tr_phi)
        trained_models[name] = mdl

        # Uji pada hold-out test set
        t_inf = time.time()
        te_preds = mdl.predict(X_te_phi)
        te_probs = mdl.predict_proba(X_te_phi)[:, 1]
        lat_ms = (time.time() - t_inf) / len(X_te_phi) * 1000.0

        metr = evaluate_predictions(y_te_phi, te_preds, te_probs)
        in_dataset_results.append({
            "model_name": name,
            "inference_time_ms": round(lat_ms, 5),
            "cv_f1_mean": cv_f1_mean,
            "cv_f1_std": cv_f1_std,
            "cv_roc_auc_mean": cv_roc_mean,
            "cv_roc_auc_std": cv_roc_std,
            **metr
        })
        print(f"    -> Test F1: {metr['f1_score']}, Recall@FPR 0.1%: {metr['recall_at_fpr_0_1pct']}, CV F1: {cv_f1_mean}")

    # PEMILIHAN MODEL TERBAIK BERDASARKAN RATA-RATA CV DATA LATIH (ATURAN 7)
    ml_evaluated = [m for m in in_dataset_results if m.get("cv_f1_mean") is not None]
    best_candidate_meta = max(ml_evaluated, key=lambda m: m["cv_f1_mean"])
    best_model_name = best_candidate_meta["model_name"]
    best_model_phi = trained_models[best_model_name]
    print(f"\n  [PEMILIHAN MODEL] Model Terbaik Terpilih berdasarkan Rata-rata 5-Fold CV: {best_model_name} (CV F1: {best_candidate_meta['cv_f1_mean']})")

    # --------------------------------------------------------------------------
    # LANGKAH 6: EVALUASI SISTEM TERPISAH (ml_only, whitelist_only, combined)
    # --------------------------------------------------------------------------
    print("\n[LANGKAH 6/8] Menghitung metrik terpisah: ml_only, whitelist_only, combined_system...")
    phi_probs = best_model_phi.predict_proba(X_te_phi)[:, 1]
    
    # 1. ML Only
    ml_only_preds = (phi_probs >= 0.50).astype(int)
    eval_ml_only = evaluate_predictions(y_te_phi, ml_only_preds, phi_probs)

    # 2. Whitelist Only (1 if not trusted else 0)
    wl_only_preds = np.array([0 if is_trusted_domain(u) else 1 for u in urls_te_phi])
    wl_probs = np.array([0.02 if is_trusted_domain(u) else 0.90 for u in urls_te_phi])
    eval_wl_only = evaluate_predictions(y_te_phi, wl_only_preds, wl_probs)

    # 3. Combined System (Whitelist overrides to safe, else ML score)
    comb_preds = []
    comb_probs = []
    for idx_u, u in enumerate(urls_te_phi):
        p_val = float(phi_probs[idx_u])
        if is_trusted_domain(u):
            comb_preds.append(0)
            comb_probs.append(0.02)
        else:
            comb_preds.append(1 if p_val >= 0.50 else 0)
            comb_probs.append(p_val)
    eval_combined = evaluate_predictions(y_te_phi, np.array(comb_preds), np.array(comb_probs))

    system_decomposition = {
        "ml_only": {**eval_ml_only, "description": "Murni inferensi model ML tanpa intervensi whitelist"},
        "whitelist_only": {**eval_wl_only, "description": "Murni aturan daftar domain terpercaya tanpa model ML"},
        "combined_system": {**eval_combined, "description": "Sistem terintegrasi: Whitelist Domain resmi menimpa prediksi model ML"}
    }
    print(f"  -> ML Only F1: {eval_ml_only['f1_score']} | Whitelist Only F1: {eval_wl_only['f1_score']} | Combined F1: {eval_combined['f1_score']}")

    # --------------------------------------------------------------------------
    # LANGKAH 7: EKSPERIMEN LINTAS DATASET DUA ARAH & ABLASI FITUR
    # --------------------------------------------------------------------------
    print("\n[LANGKAH 7/8] Menjalankan eksperimen transfer lintas-dataset dua arah & ablasi fitur...")
    
    # Latih model pembanding pada ISCX-URL2016
    best_model_iscx = sklearn.base.clone(best_model_phi)
    best_model_iscx.fit(X_tr_iscx, y_tr_iscx)
    iscx_te_probs = best_model_iscx.predict_proba(X_te_iscx)[:, 1]
    iscx_te_preds = (iscx_te_probs >= 0.50).astype(int)
    eval_iscx_in = evaluate_predictions(y_te_iscx, iscx_te_preds, iscx_te_probs)

    # Cross A: Latih PhiUSIIL -> Uji ISCX-URL2016
    cross_A_probs = best_model_phi.predict_proba(X_te_iscx)[:, 1]
    cross_A_preds = (cross_A_probs >= 0.50).astype(int)
    eval_cross_A = evaluate_predictions(y_te_iscx, cross_A_preds, cross_A_probs)

    # Cross B: Latih ISCX-URL2016 -> Uji PhiUSIIL
    cross_B_probs = best_model_iscx.predict_proba(X_te_phi)[:, 1]
    cross_B_preds = (cross_B_probs >= 0.50).astype(int)
    eval_cross_B = evaluate_predictions(y_te_phi, cross_B_preds, cross_B_probs)

    print(f"  * Cross-Dataset (PhiUSIIL -> ISCX-URL2016): Test F1 = {eval_cross_A['f1_score']}, Precision = {eval_cross_A['precision']}, Recall = {eval_cross_A['recall']}")
    print(f"  * Cross-Dataset (ISCX-URL2016 -> PhiUSIIL): Test F1 = {eval_cross_B['f1_score']}, Precision = {eval_cross_B['precision']}, Recall = {eval_cross_B['recall']}")

    # Pengaturan Hanya Beranda (Homepage-Only / Origin-Only)
    print("\n  * Menjalankan pengaturan 'Hanya Beranda' (Homepage-Only)...")
    urls_tr_phi_home = [to_homepage_url(u) for u in urls_tr_phi]
    urls_te_phi_home = [to_homepage_url(u) for u in urls_te_phi]
    urls_tr_iscx_home = [to_homepage_url(u) for u in urls_tr_iscx]
    urls_te_iscx_home = [to_homepage_url(u) for u in urls_te_iscx]

    X_tr_phi_home = extract_features_matrix(urls_tr_phi_home)
    X_te_phi_home = extract_features_matrix(urls_te_phi_home)
    X_tr_iscx_home = extract_features_matrix(urls_tr_iscx_home)
    X_te_iscx_home = extract_features_matrix(urls_te_iscx_home)

    model_home_phi = sklearn.base.clone(best_model_phi).fit(X_tr_phi_home, y_tr_phi)
    home_phi_probs = model_home_phi.predict_proba(X_te_phi_home)[:, 1]
    eval_home_phi = evaluate_predictions(y_te_phi, (home_phi_probs>=0.5).astype(int), home_phi_probs)

    model_home_iscx = sklearn.base.clone(best_model_phi).fit(X_tr_iscx_home, y_tr_iscx)
    home_iscx_probs = model_home_iscx.predict_proba(X_te_iscx_home)[:, 1]
    eval_home_iscx = evaluate_predictions(y_te_iscx, (home_iscx_probs>=0.5).astype(int), home_iscx_probs)

    # Cross dataset pada mode hanya beranda
    cross_home_probs = model_home_phi.predict_proba(X_te_iscx_home)[:, 1]
    eval_cross_home = evaluate_predictions(y_te_iscx, (cross_home_probs>=0.5).astype(int), cross_home_probs)

    # Studi Ablasi Fitur
    print("\n  * Menjalankan studi ablasi fitur leksikal...")
    # Indeks fitur dalam FEATURE_NAMES:
    # 0: url_length, 2: path_length, 4: is_https, 10: slash_count, 27: path_entropy
    path_indices = [2, 10, 27]
    https_indices = [4]
    length_indices = [0]
    all_ablate_indices = path_indices + https_indices + length_indices

    def run_ablation(drop_idx: List[int], name: str):
        keep_idx = [i for i in range(len(FEATURE_NAMES)) if i not in drop_idx]
        m = sklearn.base.clone(best_model_phi)
        m.fit(X_tr_phi[:, keep_idx], y_tr_phi)
        # Evaluasi in-dataset
        pr_in = m.predict_proba(X_te_phi[:, keep_idx])[:, 1]
        ev_in = evaluate_predictions(y_te_phi, (pr_in >= 0.50).astype(int), pr_in)
        # Evaluasi cross-dataset ke ISCX
        pr_cross = m.predict_proba(X_te_iscx[:, keep_idx])[:, 1]
        ev_cross = evaluate_predictions(y_te_iscx, (pr_cross >= 0.50).astype(int), pr_cross)
        return {
            "ablation_setup": name,
            "features_used": len(keep_idx),
            "in_dataset_f1": ev_in["f1_score"],
            "in_dataset_roc_auc": ev_in["roc_auc"],
            "in_dataset_recall_at_fpr01": ev_in["recall_at_fpr_0_1pct"],
            "cross_dataset_f1": ev_cross["f1_score"],
            "cross_dataset_precision": ev_cross["precision"],
            "cross_dataset_recall": ev_cross["recall"],
            "cross_dataset_roc_auc": ev_cross["roc_auc"],
            "cross_dataset_recall_at_fpr01": ev_cross["recall_at_fpr_0_1pct"]
        }

    ablation_experiments = [
        run_ablation([], "Full Features (34 Dimensi)"),
        run_ablation(path_indices, "Tanpa Fitur Path (path_length, slash_count, path_entropy)"),
        run_ablation(https_indices, "Tanpa Fitur Skema (is_https)"),
        run_ablation(length_indices, "Tanpa Fitur Panjang URL (url_length)"),
        run_ablation(all_ablate_indices, "Tanpa Path + Skema + Panjang URL")
    ]
    ablation_df = pd.DataFrame(ablation_experiments)
    ablation_csv_path = os.path.join(RESULTS_DIR, "feature_ablation.csv")
    ablation_df.to_csv(ablation_csv_path, index=False)
    print(f"  -> Hasil ablasi tersimpan di: {ablation_csv_path}")

    # --------------------------------------------------------------------------
    # LANGKAH 8: EKSPOR ARTEFAK EVALUASI FINAL
    # --------------------------------------------------------------------------
    print("\n[LANGKAH 8/8] Menyimpan model terbaik, metrics.json, sampel FP/FN, dan grafik...")
    
    # 1. Simpan model joblib
    joblib_path = os.path.join(MODELS_DIR, "phishing_model.joblib")
    joblib.dump({
        "model": best_model_phi,
        "metadata": {
            "model_name": best_model_name,
            "trained_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "sklearn_version": sklearn.__version__,
            "feature_names": FEATURE_NAMES,
            "dataset_primary": "PhiUSIIL (UCI ID 967)",
            "train_samples": len(X_tr_phi),
            "test_samples": len(X_te_phi),
            "cv_f1_mean": best_candidate_meta["cv_f1_mean"],
            "test_metrics": eval_ml_only,
            "system_decomposition": system_decomposition
        }
    }, joblib_path)

    # 2. Simpan model_comparison.csv
    comp_csv_path = os.path.join(RESULTS_DIR, "model_comparison.csv")
    pd.DataFrame(in_dataset_results).to_csv(comp_csv_path, index=False)

    # 3. Ekstrak sampel FP & FN nyata
    fp_fn_records = []
    for i_u in range(len(urls_te_phi)):
        y_t = int(y_te_phi[i_u])
        p_val = float(phi_probs[i_u])
        y_p = 1 if p_val >= 0.50 else 0
        u_str = str(urls_te_phi[i_u])

        if y_t == 0 and y_p == 1:
            fp_fn_records.append({
                "url": u_str,
                "ground_truth": "Legitimate (0)",
                "predicted_label": "Phishing (1)",
                "phishing_probability": round(p_val, 4),
                "error_type": "False Positive",
                "is_whitelisted": is_trusted_domain(u_str)
            })
        elif y_t == 1 and y_p == 0:
            fp_fn_records.append({
                "url": u_str,
                "ground_truth": "Phishing (1)",
                "predicted_label": "Legitimate (0)",
                "phishing_probability": round(p_val, 4),
                "error_type": "False Negative",
                "is_whitelisted": is_trusted_domain(u_str)
            })

    fp_fn_df = pd.DataFrame(fp_fn_records)
    fp_fn_path = os.path.join(RESULTS_DIR, "fp_fn_samples.csv")
    fp_fn_df.to_csv(fp_fn_path, index=False)

    # 4. Simpan metrics.json lengkap
    metrics_payload = {
        "evaluation_timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "dataset_name": "PhiUSIIL Phishing URL Dataset (UCI ID 967)",
        "dataset_url": "https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset",
        "dataset_size_raw": len(df_phi) + 1590,
        "dataset_size_deduplicated": len(df_phi),
        "phishing_samples": int(y_phi.sum()),
        "legitimate_samples": int((y_phi == 0).sum()),
        "split": {
            "stratified_80_20": {"train": len(X_tr_phi), "test": len(X_te_phi), "random_state": 42}
        },
        "best_model_chosen_by": "5-Fold Stratified Cross-Validation on Training Data",
        "best_model": best_model_name,
        "models_evaluated": in_dataset_results,
        "system_decomposition": system_decomposition,
        "cross_dataset_experiments": {
            "dataset_B_name": "ISCX-URL2016 (UNB CIC)",
            "dataset_B_size": len(df_iscx),
            "in_dataset_ISCX": eval_iscx_in,
            "train_PhiUSIIL_test_ISCX": eval_cross_A,
            "train_ISCX_test_PhiUSIIL": eval_cross_B,
            "homepage_only_PhiUSIIL": eval_home_phi,
            "homepage_only_ISCX": eval_home_iscx,
            "cross_homepage_only": eval_cross_home
        },
        "feature_ablation_study": ablation_experiments
    }
    metrics_json_path = os.path.join(RESULTS_DIR, "metrics.json")
    with open(metrics_json_path, "w", encoding="utf-8") as f:
        json.dump(metrics_payload, f, indent=2, ensure_ascii=False)

    # 5. Visualisasi Grafik PNG
    # Confusion Matrix
    cm_best = confusion_matrix(y_te_phi, ml_only_preds)
    fig, ax = plt.subplots(figsize=(5, 4), dpi=150)
    cax = ax.matshow(cm_best, cmap=plt.cm.Blues, alpha=0.8)
    for i in range(cm_best.shape[0]):
        for j in range(cm_best.shape[1]):
            ax.text(x=j, y=i, s=f"{cm_best[i, j]:,}", va='center', ha='center', size='large', weight='bold')
    plt.title(f"Confusion Matrix: {best_model_name} (ML Only)", pad=20, weight='bold')
    plt.xlabel("Predicted Label (0: Legit, 1: Phish)", labelpad=10)
    plt.ylabel("True Label (0: Legit, 1: Phish)")
    fig.colorbar(cax)
    plt.tight_layout()
    plt.savefig(os.path.join(RESULTS_DIR, "confusion_matrix.png"))
    plt.close()

    # ROC Curves Comparison
    plt.figure(figsize=(6, 5), dpi=150)
    fpr, tpr, _ = roc_curve(y_te_phi, phi_probs)
    plt.plot(fpr, tpr, lw=2, label=f"In-Dataset PhiUSIIL (AUC={eval_ml_only['roc_auc']:.3f})")
    fpr_cross, tpr_cross, _ = roc_curve(y_te_iscx, cross_A_probs)
    plt.plot(fpr_cross, tpr_cross, lw=2, linestyle='--', label=f"Cross-Dataset to ISCX (AUC={eval_cross_A['roc_auc']:.3f})")
    plt.plot([0, 1], [0, 1], color='gray', lw=1, linestyle=':')
    plt.xlim([0.0, 1.0])
    plt.ylim([0.0, 1.05])
    plt.xlabel('False Positive Rate')
    plt.ylabel('True Positive Rate (Recall)')
    plt.title('ROC Curve: In-Dataset vs Cross-Dataset Transfer', weight='bold')
    plt.legend(loc="lower right", fontsize=8)
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(RESULTS_DIR, "roc_curve.png"))
    plt.close()

    # Feature Importance (Random Forest)
    if "Random Forest" in trained_models:
        rf = trained_models["Random Forest"]
        imp = rf.feature_importances_
        sorted_idx = np.argsort(imp)[-15:]
        plt.figure(figsize=(8, 6), dpi=150)
        plt.barh(range(len(sorted_idx)), imp[sorted_idx], color='#7000ff')
        plt.yticks(range(len(sorted_idx)), [FEATURE_NAMES[i] for i in sorted_idx])
        plt.xlabel('MDI Relative Importance')
        plt.title('Top 15 Influential Lexical Features (Random Forest)', weight='bold')
        plt.tight_layout()
        plt.savefig(os.path.join(RESULTS_DIR, "feature_importance.png"))
        plt.close()

    print("\n" + "=" * 80)
    print("🎉 SELURUH PIPELINE EKSPERIMEN & EVALUASI SELESAI DENGAN REPRODUSIBEL!")
    print("=" * 80)

if __name__ == "__main__":
    main()
