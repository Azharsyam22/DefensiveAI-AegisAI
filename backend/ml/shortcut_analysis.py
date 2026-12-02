"""
Script: backend/ml/shortcut_analysis.py
Deskripsi: Analisis bukti empiris shortcut learning pada dataset URL.
1. Evaluasi Baseline Regex Sederhana:
   Pola: r"^https://www\.[^/?#]+$"
   Aturan: Jika cocok -> Prediksi Legitimate (0), jika tidak -> Prediksi Phishing (1).
   Dihitung untuk PhiUSIIL dan ISCX-URL2016.
2. Ekstraksi Aturan Decision Tree (max_depth=3) via export_text.
Menyimpan hasil ke:
   - backend/results/shortcut_evidence.json
   - backend/results/shortcut_evidence.txt
"""

import os
import sys
import re
import json
import numpy as np
import pandas as pd
from urllib.parse import urlparse
from sklearn.tree import DecisionTreeClassifier, export_text
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from backend.ml.normalization import normalize_url
from backend.ml.features import extract_features_original, FEATURE_NAMES_ORIGINAL

DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))
RESULTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "results"))
PHIUSIIL_PATH = os.path.join(DATA_DIR, "PhiUSIIL_Phishing_URL_Dataset.csv")
ISCX_PATH = os.path.join(DATA_DIR, "ISCX_URL2016.csv")
JSON_OUT_PATH = os.path.join(RESULTS_DIR, "shortcut_evidence.json")
TXT_OUT_PATH = os.path.join(RESULTS_DIR, "shortcut_evidence.txt")

SHORTCUT_REGEX = re.compile(r"^https://www\.[^/?#]+$", re.IGNORECASE)

def evaluate_regex_rule(urls: list, y_true: np.ndarray) -> dict:
    """
    Evaluasi aturan regex:
    Jika match r"^https://www\.[^/?#]+$" -> Prediksi 0 (Sah)
    Jika tidak match -> Prediksi 1 (Phishing)
    """
    y_pred = np.array([0 if SHORTCUT_REGEX.match(str(u).strip()) else 1 for u in urls])
    
    cm = confusion_matrix(y_true, y_pred)
    tn, fp, fn, tp = cm.ravel()
    
    acc = float(accuracy_score(y_true, y_pred))
    prec = float(precision_score(y_true, y_pred, zero_division=0))
    rec = float(recall_score(y_true, y_pred, zero_division=0))
    f1 = float(f1_score(y_true, y_pred, zero_division=0))
    roc_auc = float(roc_auc_score(y_true, y_pred))
    
    return {
        "regex_pattern": r"^https://www\.[^/?#]+$",
        "rule_description": "Jika cocok pola '^https://www.[^/?#]+$' -> Sah (0), selainnya -> Phishing (1)",
        "accuracy": round(acc, 4),
        "precision": round(prec, 4),
        "recall": round(rec, 4),
        "f1_score": round(f1, 4),
        "roc_auc": round(roc_auc, 4),
        "confusion_matrix": {
            "tp": int(tp), "fp": int(fp), "tn": int(tn), "fn": int(fn)
        }
    }

def fit_and_export_tree(X: np.ndarray, y: np.ndarray, feature_names: list, dataset_name: str) -> tuple:
    """Melatih pohon keputusan dangkal (depth=3) dan mengekspor representasi teks aturan percabangannya."""
    tree = DecisionTreeClassifier(max_depth=3, random_state=42)
    tree.fit(X, y)
    
    y_pred = tree.predict(X)
    y_prob = tree.predict_proba(X)[:, 1]
    
    tree_text = export_text(tree, feature_names=feature_names)
    f1 = float(f1_score(y, y_pred, zero_division=0))
    roc_auc = float(roc_auc_score(y, y_prob))
    
    tree_dict = {
        "dataset": dataset_name,
        "max_depth": 3,
        "train_f1": round(f1, 4),
        "train_roc_auc": round(roc_auc, 4),
        "rules_text": tree_text
    }
    return tree_dict, tree_text

def run_shortcut_analysis():
    os.makedirs(RESULTS_DIR, exist_ok=True)
    evidence_data = {}
    txt_lines = []
    
    txt_lines.append("=" * 80)
    txt_lines.append("BUKTI EMPIRIS SHORTCUT LEARNING: POLA SINTAKS VS MODEL MACHINE LEARNING")
    txt_lines.append("=" * 80)
    txt_lines.append("")
    
    # 1. Dataset PhiUSIIL
    if os.path.exists(PHIUSIIL_PATH):
        print("[INFO] Menganalisis shortcut learning pada PhiUSIIL...")
        df_phi = pd.read_csv(PHIUSIIL_PATH, usecols=['URL', 'label'], low_memory=False)
        # Standarisasi label: 1 = Phishing, 0 = Legitimate
        df_phi['target'] = (df_phi['label'] == 0).astype(int)
        df_phi['clean_url'] = df_phi['URL'].astype(str).str.strip().str.rstrip('/')
        df_phi = df_phi.drop_duplicates(subset=['clean_url']).reset_index(drop=True)
        
        urls_phi = df_phi['URL'].tolist()
        y_phi = df_phi['target'].values
        
        # Regex baseline
        regex_phi = evaluate_regex_rule(urls_phi, y_phi)
        
        # Decision tree rules
        # Subsample jika dataset terlalu besar untuk ekstraksi cepat (ambil 40.000 sampel seimbang)
        sample_phi = df_phi.sample(n=min(40000, len(df_phi)), random_state=42)
        X_phi = np.array([extract_features_original(u) for u in sample_phi['URL']])
        y_phi_sub = sample_phi['target'].values
        tree_phi_dict, tree_phi_text = fit_and_export_tree(X_phi, y_phi_sub, FEATURE_NAMES_ORIGINAL, "PhiUSIIL")
        
        evidence_data["PhiUSIIL"] = {
            "total_samples": len(df_phi),
            "regex_baseline": regex_phi,
            "decision_tree_depth3": tree_phi_dict
        }
        
        txt_lines.append("--- 1. DATASET PHIUSIIL (UCI ID 967) ---")
        txt_lines.append(f"Pola Regex: {regex_phi['regex_pattern']}")
        txt_lines.append(f"Akurasi: {regex_phi['accuracy']*100:.2f}% | Precision: {regex_phi['precision']*100:.2f}% | Recall: {regex_phi['recall']*100:.2f}% | F1: {regex_phi['f1_score']*100:.2f}% | ROC-AUC: {regex_phi['roc_auc']*100:.2f}%")
        txt_lines.append(f"Confusion Matrix: TP={regex_phi['confusion_matrix']['tp']}, FP={regex_phi['confusion_matrix']['fp']}, TN={regex_phi['confusion_matrix']['tn']}, FN={regex_phi['confusion_matrix']['fn']}")
        txt_lines.append("\nAturan Pohon Keputusan (Depth=3) PhiUSIIL:")
        txt_lines.append(tree_phi_text)
        txt_lines.append("-" * 80)
        txt_lines.append("")
        
    # 2. Dataset ISCX-URL2016
    if os.path.exists(ISCX_PATH):
        print("[INFO] Menganalisis shortcut learning pada ISCX-URL2016...")
        df_iscx = pd.read_csv(ISCX_PATH, usecols=['URL', 'label'], low_memory=False)
        df_iscx['target'] = df_iscx['label'].astype(int)
        df_iscx['clean_url'] = df_iscx['URL'].astype(str).str.strip().str.rstrip('/')
        df_iscx = df_iscx.drop_duplicates(subset=['clean_url']).reset_index(drop=True)
        
        urls_iscx = df_iscx['URL'].tolist()
        y_iscx = df_iscx['target'].values
        
        # Regex baseline
        regex_iscx = evaluate_regex_rule(urls_iscx, y_iscx)
        
        # Decision tree rules
        sample_iscx = df_iscx.sample(n=min(30000, len(df_iscx)), random_state=42)
        X_iscx = np.array([extract_features_original(u) for u in sample_iscx['URL']])
        y_iscx_sub = sample_iscx['target'].values
        tree_iscx_dict, tree_iscx_text = fit_and_export_tree(X_iscx, y_iscx_sub, FEATURE_NAMES_ORIGINAL, "ISCX-URL2016")
        
        evidence_data["ISCX-URL2016"] = {
            "total_samples": len(df_iscx),
            "regex_baseline": regex_iscx,
            "decision_tree_depth3": tree_iscx_dict
        }
        
        txt_lines.append("--- 2. DATASET ISCX-URL2016 (UNB CIC) ---")
        txt_lines.append(f"Pola Regex: {regex_iscx['regex_pattern']}")
        txt_lines.append(f"Akurasi: {regex_iscx['accuracy']*100:.2f}% | Precision: {regex_iscx['precision']*100:.2f}% | Recall: {regex_iscx['recall']*100:.2f}% | F1: {regex_iscx['f1_score']*100:.2f}% | ROC-AUC: {regex_iscx['roc_auc']*100:.2f}%")
        txt_lines.append(f"Confusion Matrix: TP={regex_iscx['confusion_matrix']['tp']}, FP={regex_iscx['confusion_matrix']['fp']}, TN={regex_iscx['confusion_matrix']['tn']}, FN={regex_iscx['confusion_matrix']['fn']}")
        txt_lines.append("\nAturan Pohon Keputusan (Depth=3) ISCX-URL2016:")
        txt_lines.append(tree_iscx_text)
        txt_lines.append("-" * 80)
        txt_lines.append("")

    # Simpan berkas JSON dan TXT
    with open(JSON_OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(evidence_data, f, indent=2)
        
    with open(TXT_OUT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(txt_lines))
        
    print(f"[SUCCESS] Shortcut evidence berhasil disimpan ke:")
    print(f"  - {JSON_OUT_PATH}")
    print(f"  - {TXT_OUT_PATH}")
    return evidence_data

if __name__ == "__main__":
    run_shortcut_analysis()
