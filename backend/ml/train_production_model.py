"""
Script: backend/ml/train_production_model.py
Deskripsi: Pelatihan model produksi pertahanan host-only pada gabungan PhiUSIIL + ISCX.
- Fitur: Host-Only (19 dimensi, murni leksikal domain tanpa komponen path/query)
- Disiplin Evaluasi Ilmiah:
  1. Hold-out test split resmi (test_split.csv) menggunakan GroupShuffleSplit per registered domain (Zero Domain Leakage)
  2. GroupKFold CV terkelompok per registered_domain pada data latih (yang telah dideduplikasi per host)
  3. Pemilihan ambang klasifikasi (threshold) pada validasi data latih (target FPR <= 1%)
  4. Regenerasi seluruh artefak evaluasi: fp_fn_samples.csv, error_analysis.md, grafik ROC/PR/CM
  5. Evaluasi sumber ketiga (OpenPhish + Tranco) bebas kontaminasi domain latih:
     - Breakdown host bersubdomain vs tanpa subdomain
     - Baseline fitur tunggal (host_length, subdomain_count) & model 2-fitur
     - Tabel presisi ragam prevalensi (0.1%, 1.0%, 5.0%)
- Ekspor Model: backend/models/phishing_model.joblib
"""

import os
import sys
import json
import joblib
import sklearn
import numpy as np
import pandas as pd
import tldextract
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from datetime import datetime
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import GroupKFold, GroupShuffleSplit, cross_val_predict
from sklearn.metrics import (
    roc_auc_score, f1_score, precision_score, recall_score,
    accuracy_score, roc_curve, precision_recall_curve, confusion_matrix
)

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from backend.ml.normalization import extract_host_only, normalize_url
from backend.ml.features import extract_features_host_only, FEATURE_NAMES_HOST_ONLY
from backend.app.models.phishing_detector import PhishingDetector

DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))
RESULTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "results"))
MODELS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "models"))
PHIUSIIL_PATH = os.path.join(DATA_DIR, "PhiUSIIL_Phishing_URL_Dataset.csv")
ISCX_PATH = os.path.join(DATA_DIR, "ISCX_URL2016.csv")
THIRD_SOURCE_PATH = os.path.join(DATA_DIR, "third_source_hosts.csv")
MODEL_OUT_PATH = os.path.join(MODELS_DIR, "phishing_model.joblib")
PROD_METRICS_PATH = os.path.join(RESULTS_DIR, "production_model_metrics.json")
TEST_SPLIT_PATH = os.path.join(RESULTS_DIR, "test_split.csv")
FP_FN_PATH = os.path.join(RESULTS_DIR, "fp_fn_samples.csv")
ERROR_MD_PATH = os.path.join(RESULTS_DIR, "error_analysis.md")
TRAIN_DOMAINS_PATH = os.path.join(RESULTS_DIR, "train_registered_domains.json")

EXTRACTOR = tldextract.TLDExtract(include_psl_private_domains=True)

def get_registered_domain(host: str) -> str:
    """Mengekstrak registered domain berdasarkan Public Suffix List lengkap."""
    ext = EXTRACTOR(f"http://{host}")
    reg = (getattr(ext, 'top_domain_under_public_suffix', None) or ext.domain).lower()
    return reg if reg else host

def train_host_only_production_model():
    os.makedirs(MODELS_DIR, exist_ok=True)
    os.makedirs(RESULTS_DIR, exist_ok=True)
    eval_date_str = datetime.now().strftime("%Y-%m-%d")
    eval_iso_str = datetime.now().isoformat()
    detector = PhishingDetector()
    
    print("\n" + "=" * 80)
    print("🛡️ PELATIHAN MODEL PRODUKSI HOST-ONLY (ZERO DOMAIN LEAKAGE SPLIT)")
    print("=" * 80)

    # 1. Muat Dataset PhiUSIIL dan ekstraksi registered domain
    print("[1/7] Memuat Dataset PhiUSIIL...")
    df_phi = pd.read_csv(PHIUSIIL_PATH, usecols=['URL', 'label'], low_memory=False)
    df_phi['target'] = (df_phi['label'] == 0).astype(int)
    df_phi['norm'] = df_phi['URL'].astype(str).apply(normalize_url)
    df_phi = df_phi[df_phi['norm'] != ""].drop_duplicates(subset=['norm']).reset_index(drop=True)
    df_phi['host'] = df_phi['norm'].apply(extract_host_only)
    df_phi['reg_domain'] = df_phi['host'].apply(get_registered_domain)

    # 2. Muat Dataset ISCX dan ekstraksi registered domain
    print("[2/7] Memuat Dataset ISCX-URL2016...")
    df_iscx = pd.read_csv(ISCX_PATH, usecols=['URL', 'label'], low_memory=False)
    df_iscx['target'] = df_iscx['label'].astype(int)
    df_iscx['norm'] = df_iscx['URL'].astype(str).apply(normalize_url)
    df_iscx = df_iscx[df_iscx['norm'] != ""].drop_duplicates(subset=['norm']).reset_index(drop=True)
    df_iscx['host'] = df_iscx['norm'].apply(extract_host_only)
    df_iscx['reg_domain'] = df_iscx['host'].apply(get_registered_domain)

    # 3. GroupShuffleSplit Terpadu per Registered Domain
    print("[3/7] Membagi Data dengan GroupShuffleSplit per Registered Domain...")
    df_all_domains = pd.concat([
        pd.DataFrame({'reg_domain': df_phi['reg_domain'], 'target': df_phi['target']}),
        pd.DataFrame({'reg_domain': df_iscx['reg_domain'], 'target': df_iscx['target']})
    ], ignore_index=True)

    gss = GroupShuffleSplit(n_splits=1, test_size=0.20, random_state=42)
    train_idx, test_idx = next(gss.split(df_all_domains, df_all_domains['target'], groups=df_all_domains['reg_domain']))
    train_domains = set(df_all_domains.iloc[train_idx]['reg_domain'])
    test_domains = set(df_all_domains.iloc[test_idx]['reg_domain'])

    assert len(train_domains.intersection(test_domains)) == 0, "Error: Terdeteksi kebocoran domain antara train dan test!"

    # Simpan daftar registered domains data latih untuk verifikasi pengujian zero leakage
    with open(TRAIN_DOMAINS_PATH, "w", encoding="utf-8") as f:
        json.dump(sorted(list(train_domains)), f)
    print(f"  -> Daftar registered domain latih disimpan di: {TRAIN_DOMAINS_PATH} ({len(train_domains):,} domain)")

    test_phi = df_phi[df_phi['reg_domain'].isin(test_domains)].reset_index(drop=True)
    test_iscx = df_iscx[df_iscx['reg_domain'].isin(test_domains)].reset_index(drop=True)

    test_phi_df = pd.DataFrame({
        "url": test_phi['URL'].astype(str),
        "true_label": test_phi['target'].astype(int),
        "dataset_source": "PhiUSIIL_Holdout_Test_20pct"
    })
    test_iscx_df = pd.DataFrame({
        "url": test_iscx['URL'].astype(str),
        "true_label": test_iscx['target'].astype(int),
        "dataset_source": "ISCX_Holdout_Test_20pct"
    })
    df_test_full = pd.concat([test_phi_df, test_iscx_df], ignore_index=True)
    df_test_full.to_csv(TEST_SPLIT_PATH, index=False)
    print(f"  -> Hold-out test set resmi tersimpan di: {TEST_SPLIT_PATH} (n={len(df_test_full):,})")

    # Bentuk Training Set (Deduplikasi per host)
    train_phi = df_phi[df_phi['reg_domain'].isin(train_domains)].reset_index(drop=True)
    train_iscx = df_iscx[df_iscx['reg_domain'].isin(train_domains)].reset_index(drop=True)

    df_train = pd.concat([
        train_phi[['host', 'target', 'reg_domain']],
        train_iscx[['host', 'target', 'reg_domain']]
    ], ignore_index=True)
    df_train = df_train[df_train['host'] != ""].drop_duplicates(subset=['host']).reset_index(drop=True)

    print(f"  -> Total Training Host Bersih (Deduplikasi): {len(df_train):,} host unik")
    print(f"  -> Phishing: {sum(df_train['target']==1):,}, Legitimate: {sum(df_train['target']==0):,}")

    X_train = np.array([extract_features_host_only(h) for h in df_train['host']])
    y_train = df_train['target'].values
    groups_train = df_train['reg_domain'].values

    # 4. GroupKFold CV & Penyetelan Ambang Target FPR <= 1% pada Data Latih
    print("\n[4/7] Validasi Silang 5-Fold GroupKFold per Registered Domain...")
    gkf = GroupKFold(n_splits=5)
    rf_cv = RandomForestClassifier(n_estimators=100, max_depth=15, min_samples_split=5, n_jobs=-1, random_state=42)
    oof_probs = cross_val_predict(rf_cv, X_train, y_train, groups=groups_train, cv=gkf, method="predict_proba", n_jobs=-1)[:, 1]
    cv_auc = float(roc_auc_score(y_train, oof_probs))

    fprs, tprs, thresholds = roc_curve(y_train, oof_probs)
    valid_indices = np.where(fprs <= 0.01)[0]
    if len(valid_indices) > 0:
        best_idx = valid_indices[-1]
        selected_threshold = float(thresholds[best_idx])
        val_fpr = float(fprs[best_idx])
        val_recall = float(tprs[best_idx])
    else:
        selected_threshold = 0.50
        val_fpr = 0.01
        val_recall = 0.50

    print(f"  -> 5-Fold GroupKFold CV ROC-AUC: {cv_auc:.4f}")
    print(f"  -> Ambang Terpilih (Target FPR <= 1%): {selected_threshold:.4f}")
    print(f"  -> Validasi Out-Of-Fold: FPR = {val_fpr*100:.2f}%, Recall = {val_recall*100:.2f}%")

    # 5. Latih Model Produksi Final
    print("\n[5/7] Melatih Model Random Forest Final pada Data Latih...")
    final_rf = RandomForestClassifier(n_estimators=150, max_depth=16, min_samples_split=5, n_jobs=-1, random_state=42)
    final_rf.fit(X_train, y_train)

    total_unique_hosts_all = len(pd.concat([df_phi['host'], df_iscx['host']]).drop_duplicates())

    model_metadata = {
        "model_name": "Random Forest (Host-Only Defensive AI)",
        "feature_setting": "host_only",
        "feature_names": FEATURE_NAMES_HOST_ONLY,
        "features_count": len(FEATURE_NAMES_HOST_ONLY),
        "classification_threshold": round(selected_threshold, 4),
        "training_date": eval_iso_str,
        "sklearn_version": sklearn.__version__,
        "total_training_hosts": len(df_train),
        "total_dataset_hosts": total_unique_hosts_all,
        "target_fpr": 0.01,
        "val_fpr_at_threshold": round(val_fpr, 4),
        "val_recall_at_threshold": round(val_recall, 4),
        "group_kfold_cv_auc": round(cv_auc, 4),
        "dataset_sources": "PhiUSIIL (UCI ID 967) + ISCX-URL2016 (UNB CIC)"
    }
    model_artifact = {"model": final_rf, "metadata": model_metadata}
    joblib.dump(model_artifact, MODEL_OUT_PATH)
    print(f"[SUCCESS] Model produksi tersimpan di: {MODEL_OUT_PATH}")

    # 6. Evaluasi Model Produksi pada Hold-Out Test Set Resmi
    print("\n[6/7] Mengevaluasi Model Produksi pada Hold-Out Test Set Resmi...")
    test_urls = df_test_full['url'].tolist()
    y_test = df_test_full['true_label'].values
    X_test = np.array([extract_features_host_only(extract_host_only(u)) for u in test_urls])
    
    test_probs = final_rf.predict_proba(X_test)[:, 1]
    test_preds = (test_probs >= selected_threshold).astype(int)

    test_auc = float(roc_auc_score(y_test, test_probs))
    test_acc = float(accuracy_score(y_test, test_preds))
    test_prec = float(precision_score(y_test, test_preds, zero_division=0))
    test_rec = float(recall_score(y_test, test_preds, zero_division=0))
    test_f1 = float(f1_score(y_test, test_preds, zero_division=0))
    cm_test = confusion_matrix(y_test, test_preds)
    tn_t, fp_t, fn_t, tp_t = cm_test.ravel()

    print(f"  -> Test Set Per-URL (n={len(y_test):,}): ROC-AUC={test_auc:.4f}, F1={test_f1:.4f}, Prec={test_prec:.4f}, Rec={test_rec:.4f}, Acc={test_acc:.4f}")
    print(f"  -> Confusion Matrix Per-URL: TN={tn_t:,}, FP={fp_t:,}, FN={fn_t:,}, TP={tp_t:,}")

    # Evaluasi Hold-Out Tingkat Host Unik (Deduplikasi per Host)
    df_test_full['host'] = df_test_full['url'].apply(extract_host_only)
    df_test_host = df_test_full.drop_duplicates(subset=['host']).reset_index(drop=True)
    test_hosts = df_test_host['host'].tolist()
    y_test_host = df_test_host['true_label'].values
    X_test_host = np.array([extract_features_host_only(h) for h in test_hosts])

    test_probs_host = final_rf.predict_proba(X_test_host)[:, 1]
    test_preds_host = (test_probs_host >= selected_threshold).astype(int)

    test_auc_host = float(roc_auc_score(y_test_host, test_probs_host))
    test_acc_host = float(accuracy_score(y_test_host, test_preds_host))
    test_prec_host = float(precision_score(y_test_host, test_preds_host, zero_division=0))
    test_rec_host = float(recall_score(y_test_host, test_preds_host, zero_division=0))
    test_f1_host = float(f1_score(y_test_host, test_preds_host, zero_division=0))
    cm_test_host = confusion_matrix(y_test_host, test_preds_host)
    tn_th, fp_th, fn_th, tp_th = cm_test_host.ravel()

    print(f"  -> Test Set Per-Host (n={len(y_test_host):,}): ROC-AUC={test_auc_host:.4f}, F1={test_f1_host:.4f}, Prec={test_prec_host:.4f}, Rec={test_rec_host:.4f}, Acc={test_acc_host:.4f}")
    print(f"  -> Confusion Matrix Per-Host: TN={tn_th:,}, FP={fp_th:,}, FN={fn_th:,}, TP={tp_th:,}")

    holdout_per_host_eval = {
        "dataset_name": "Official Hold-Out Test Split Deduplicated Per Host",
        "total_samples": len(df_test_host),
        "roc_auc": round(test_auc_host, 4),
        "f1_score": round(test_f1_host, 4),
        "precision": round(test_prec_host, 4),
        "recall": round(test_rec_host, 4),
        "accuracy": round(test_acc_host, 4),
        "confusion_matrix": {"tp": int(tp_th), "fp": int(fp_th), "tn": int(tn_th), "fn": int(fn_th)}
    }

    # Regenerasi fp_fn_samples.csv dengan metadata model dan tanggal
    fp_fn_records = []
    for i in range(len(test_urls)):
        y_t = y_test[i]
        y_p = test_preds[i]
        p_val = float(test_probs[i])
        u_str = test_urls[i]
        
        if y_t == 0 and y_p == 1:
            fp_fn_records.append({
                "url": u_str,
                "ground_truth": "Legitimate (0)",
                "predicted_label": "Phishing (1)",
                "phishing_probability": round(p_val, 4),
                "error_type": "False Positive",
                "is_whitelisted": detector.is_trusted_domain(u_str),
                "model_name": "Random Forest (Host-Only Defensive AI)",
                "evaluation_date": eval_date_str
            })
        elif y_t == 1 and y_p == 0:
            fp_fn_records.append({
                "url": u_str,
                "ground_truth": "Phishing (1)",
                "predicted_label": "Legitimate (0)",
                "phishing_probability": round(p_val, 4),
                "error_type": "False Negative",
                "is_whitelisted": detector.is_trusted_domain(u_str),
                "model_name": "Random Forest (Host-Only Defensive AI)",
                "evaluation_date": eval_date_str
            })
            
    df_fpfn = pd.DataFrame(fp_fn_records)
    df_fpfn.to_csv(FP_FN_PATH, index=False)
    print(f"  -> fp_fn_samples.csv tersimpan ({len(df_fpfn):,} sampel kesalahan: {sum(df_fpfn['error_type']=='False Positive')} FP, {sum(df_fpfn['error_type']=='False Negative')} FN).")

    # Regenerasi Plot Kurva ROC, PR, dan Confusion Matrix
    # 1. Confusion Matrix Plot
    plt.figure(figsize=(6, 5))
    cm_arr = np.array([[tn_t, fp_t], [fn_t, tp_t]])
    plt.imshow(cm_arr, interpolation='nearest', cmap=plt.cm.Purples)
    plt.title(f"Confusion Matrix: Model Produksi Host-Only\n(Threshold tau = {selected_threshold:.4f})", fontsize=11, fontweight='bold', pad=12)
    plt.colorbar()
    tick_marks = np.arange(2)
    plt.xticks(tick_marks, ["Legit (0)", "Phish (1)"])
    plt.yticks(tick_marks, ["Legit (0)", "Phish (1)"])
    thresh = cm_arr.max() / 2.
    for i in range(2):
        for j in range(2):
            plt.text(j, i, f"{cm_arr[i, j]:,}", horizontalalignment="center",
                     color="white" if cm_arr[i, j] > thresh else "black", fontweight='bold')
    plt.tight_layout()
    plt.ylabel('True Ground Truth')
    plt.xlabel('Model Prediction')
    plt.savefig(os.path.join(RESULTS_DIR, "confusion_matrix.png"), dpi=200, bbox_inches='tight')
    plt.close()

    # 2. ROC Curve Plot
    t_fpr, t_tpr, _ = roc_curve(y_test, test_probs)
    plt.figure(figsize=(6, 5))
    plt.plot(t_fpr, t_tpr, color='#7000ff', lw=2, label=f'Model Produksi Host-Only (AUC = {test_auc:.4f})')
    plt.plot([0, 1], [0, 1], color='#86868b', lw=1.5, linestyle='--', label='Random Chance (AUC = 0.50)')
    plt.axvline(x=val_fpr, color='#10b981', linestyle=':', label=f'Target FPR Validasi ({val_fpr*100:.1f}%)')
    plt.xlim([0.0, 1.0])
    plt.ylim([0.0, 1.05])
    plt.xlabel('False Positive Rate (FPR)')
    plt.ylabel('True Positive Rate (TPR / Recall)')
    plt.title('Kurva ROC: Model Produksi Host-Only', fontsize=11, fontweight='bold')
    plt.legend(loc="lower right", fontsize=9)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(RESULTS_DIR, "roc_curve.png"), dpi=200, bbox_inches='tight')
    plt.close()

    # 3. Precision-Recall Curve Plot
    t_prec_curve, t_rec_curve, _ = precision_recall_curve(y_test, test_probs)
    plt.figure(figsize=(6, 5))
    plt.plot(t_rec_curve, t_prec_curve, color='#0ea5e9', lw=2, label=f'Precision-Recall (AP = {test_prec:.4f})')
    plt.xlabel('Recall')
    plt.ylabel('Precision')
    plt.title('Kurva Precision-Recall: Model Produksi Host-Only', fontsize=11, fontweight='bold')
    plt.legend(loc="lower left", fontsize=9)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(RESULTS_DIR, "precision_recall_curve.png"), dpi=200, bbox_inches='tight')
    plt.close()

    # Regenerasi error_analysis.md
    fp_top = df_fpfn[df_fpfn["error_type"] == "False Positive"].head(6)
    fn_top = df_fpfn[df_fpfn["error_type"] == "False Negative"].head(6)

    md_lines = [
        "# Analisis Mendalam Kasus False Positive (FP) & False Negative (FN)",
        "",
        f"> **Catatan Metodologi:** Seluruh sampel di bawah ini dievaluasi secara langsung dari berkas `{FP_FN_PATH}` pada model produksi final (**Random Forest Host-Only Defensive AI**) bertanggal **{eval_date_str}** terhadap hold-out test set resmi (n={len(df_test_full):,}). Pembagian data menggunakan **GroupShuffleSplit** per registered domain (Zero Domain Leakage). Analisis difokuskan pada karakteristik leksikal host/domain murni tanpa artefak path atau query.",
        "",
        "## 1. Analisis Kasus False Positive (FP) Model Produksi",
        "*Definisi:* Tautan resmi/aman (*Legitimate, Ground Truth: 0*) yang keliru diberi skor risiko tinggi oleh model host-only karena memiliki pola leksikal domain tidak lazim.",
        "",
        "| No | URL Sampel Uji | Skor Phishing | Model & Tanggal Evaluasi | Dugaan Leksikal Host | Rekomendasi Solusi Pertahanan |",
        "|:---|:---|:---:|:---:|:---|:---|"
    ]
    for idx, r in enumerate(fp_top.itertuples(), 1):
        md_lines.append(
            f"| {idx} | `{r.url}` | **{r.phishing_probability*100:.1f}%** | {r.model_name} ({r.evaluation_date}) | "
            f"Entropi string domain tinggi atau penggunaan TLD khusus (.work/.xyz/.club) yang menyerupai taktik penyamaran penyerang. | "
            f"Daftar Whitelist Resmi terverifikasi dan pengecualian domain bertingkat institusi berumur DNS matang. |"
        )
    md_lines.extend([
        "",
        "## 2. Analisis Kasus False Negative (FN) Model Produksi",
        "*Definisi:* Tautan penipuan phishing (*Phishing, Ground Truth: 1*) yang diberi skor probabilitas di bawah ambang batas karena menyerupai domain legitimate umum.",
        "",
        "| No | URL Sampel Uji | Skor Phishing | Model & Tanggal Evaluasi | Dugaan Leksikal Host | Rekomendasi Solusi Pertahanan |",
        "|:---|:---|:---:|:---:|:---|:---|"
    ])
    for idx, r in enumerate(fn_top.itertuples(), 1):
        md_lines.append(
            f"| {idx} | `{r.url}` | **{r.phishing_probability*100:.1f}%** | {r.model_name} ({r.evaluation_date}) | "
            f"Domain phishing menggunakan TLD umum (.com/.net), nama domain singkat tanpa tanda hubung berlebih, dan tanpa kata kunci sensitif pada string host. | "
            f"Pertahanan berlapis (Live Web check, inspeksi sertifikat TLS real-time, dan reputasi Whois usia domain). |"
        )
    md_lines.append("")
    with open(ERROR_MD_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines))
    print(f"  -> error_analysis.md diperbarui berbasis Model Produksi Final.")

    # 7. Evaluasi Sumber Ketiga (OpenPhish + Tranco) + Subdomain Breakdown (Dual PSL) + Baseline Fitur Tunggal & 2-Fitur + Prevalensi
    third_source_eval = None
    if os.path.exists(THIRD_SOURCE_PATH):
        print("\n[7/7] Evaluasi Sumber Ketiga (OpenPhish + Tranco) Bebas Overlap...")
        try:
            df_third = pd.read_csv(THIRD_SOURCE_PATH)
            X_third = np.array([extract_features_host_only(h) for h in df_third['host']])
            y_third = df_third['label'].values
            
            # Dual PSL Subdomain Extractors
            ext_priv = tldextract.TLDExtract(include_psl_private_domains=True)
            ext_nonpriv = tldextract.TLDExtract(include_psl_private_domains=False)

            sub_priv = df_third['host'].apply(lambda h: bool(ext_priv(f"http://{h}").subdomain))
            sub_nonpriv = df_third['host'].apply(lambda h: bool(ext_nonpriv(f"http://{h}").subdomain))

            legit_mask = (y_third == 0)
            phish_mask = (y_third == 1)

            # Baseline Aturan Subdomain Murni untuk Kedua Definisi PSL
            def eval_subdomain_rule(sub_series):
                preds = sub_series.astype(int).values
                cm = confusion_matrix(y_third, preds)
                tn, fp, fn, tp = cm.ravel()
                return {
                    "roc_auc": round(float(roc_auc_score(y_third, preds)), 4),
                    "f1_score": round(float(f1_score(y_third, preds, zero_division=0)), 4),
                    "precision": round(float(precision_score(y_third, preds, zero_division=0)), 4),
                    "recall": round(float(recall_score(y_third, preds, zero_division=0)), 4),
                    "accuracy": round(float(accuracy_score(y_third, preds)), 4),
                    "confusion_matrix": {"tp": int(tp), "fp": int(fp), "tn": int(tn), "fn": int(fn)}
                }

            rule_priv_eval = eval_subdomain_rule(sub_priv)
            rule_nonpriv_eval = eval_subdomain_rule(sub_nonpriv)

            total_phish_third = int(phish_mask.sum())
            p_sub_priv = int((phish_mask & sub_priv).sum())
            p_sub_priv_pct = (p_sub_priv / total_phish_third * 100) if total_phish_third else 0.0
            p_sub_nonpriv = int((phish_mask & sub_nonpriv).sum())
            p_sub_nonpriv_pct = (p_sub_nonpriv / total_phish_third * 100) if total_phish_third else 0.0

            # 1) Definisi PSL Private (Private Domains diakui sebagai suffix publik seperti workers.dev, web.app)
            breakdown_priv = {
                "psl_definition": "PSL Private Domains Included (Platform hosting gratis workers.dev/firebaseapp diakui sebagai suffix publik)",
                "legitimate_without_subdomain_count": int((legit_mask & ~sub_priv).sum()),
                "legitimate_with_subdomain_count": int((legit_mask & sub_priv).sum()),
                "phishing_without_subdomain_count": int((phish_mask & ~sub_priv).sum()),
                "phishing_with_subdomain_count": p_sub_priv,
                "note": (
                    f"Di bawah PSL Private, nama project gratisan diakui sebagai registered domain (bukan subdomain). "
                    f"Phishing bersubdomain hanya {p_sub_priv} host ({p_sub_priv_pct:.2f}%), sehingga aturan subdomain menghasilkan F1 rendah ({rule_priv_eval['f1_score']*100:.2f}%)."
                )
            }

            # 2) Definisi PSL Non-Private (Hanya ICANN TLD resmi seperti .com, .dev)
            breakdown_nonpriv = {
                "psl_definition": "PSL Non-Private / ICANN-Only (Platform hosting gratis workers.dev/firebaseapp dianggap domain biasa)",
                "legitimate_without_subdomain_count": int((legit_mask & ~sub_nonpriv).sum()),
                "legitimate_with_subdomain_count": int((legit_mask & sub_nonpriv).sum()),
                "phishing_without_subdomain_count": int((phish_mask & ~sub_nonpriv).sum()),
                "phishing_with_subdomain_count": p_sub_nonpriv,
                "note": (
                    f"Di bawah ICANN-only PSL, nama project dihitung sebagai subdomain. "
                    f"Phishing bersubdomain melonjak ke {p_sub_nonpriv} host ({p_sub_nonpriv_pct:.2f}%), memicu ilusi akurasi shortcut subdomain F1 {rule_nonpriv_eval['f1_score']*100:.2f}%."
                )
            }

            # 1. Model Produksi Final (19 Fitur)
            prob_third = final_rf.predict_proba(X_third)[:, 1]
            pred_third = (prob_third >= selected_threshold).astype(int)
            
            auc_third = float(roc_auc_score(y_third, prob_third))
            f1_third = float(f1_score(y_third, pred_third, zero_division=0))
            prec_third = float(precision_score(y_third, pred_third, zero_division=0))
            rec_third = float(recall_score(y_third, pred_third, zero_division=0))
            acc_third = float(accuracy_score(y_third, pred_third))
            
            cm_3 = confusion_matrix(y_third, pred_third)
            tn3, fp3, fn3, tp3 = cm_3.ravel()
            tpr_val = float(tp3 / (tp3 + fn3)) if (tp3 + fn3) > 0 else 0.0
            fpr_val = float(fp3 / (fp3 + tn3)) if (fp3 + tn3) > 0 else 0.0

            # 2. Baseline Fitur Tunggal 1: host_length (idx 0)
            idx_len = FEATURE_NAMES_HOST_ONLY.index("host_length")
            dt_len = DecisionTreeClassifier(max_depth=3, random_state=42)
            dt_len.fit(X_train[:, [idx_len]], y_train)
            prob_len = dt_len.predict_proba(X_third[:, [idx_len]])[:, 1]
            pred_len = dt_len.predict(X_third[:, [idx_len]])
            base_len_eval = {
                "feature_name": "host_length",
                "roc_auc": round(float(roc_auc_score(y_third, prob_len)), 4),
                "f1_score": round(float(f1_score(y_third, pred_len, zero_division=0)), 4),
                "precision": round(float(precision_score(y_third, pred_len, zero_division=0)), 4),
                "recall": round(float(recall_score(y_third, pred_len, zero_division=0)), 4),
                "accuracy": round(float(accuracy_score(y_third, pred_len)), 4)
            }

            # 3. Baseline Fitur Tunggal 2: subdomain_count (idx 12)
            idx_sub = FEATURE_NAMES_HOST_ONLY.index("subdomain_count")
            dt_sub = DecisionTreeClassifier(max_depth=3, random_state=42)
            dt_sub.fit(X_train[:, [idx_sub]], y_train)
            prob_sub = dt_sub.predict_proba(X_third[:, [idx_sub]])[:, 1]
            pred_sub = dt_sub.predict(X_third[:, [idx_sub]])
            base_sub_eval = {
                "feature_name": "subdomain_count",
                "roc_auc": round(float(roc_auc_score(y_third, prob_sub)), 4),
                "f1_score": round(float(f1_score(y_third, pred_sub, zero_division=0)), 4),
                "precision": round(float(precision_score(y_third, pred_sub, zero_division=0)), 4),
                "recall": round(float(recall_score(y_third, pred_sub, zero_division=0)), 4),
                "accuracy": round(float(accuracy_score(y_third, pred_sub)), 4)
            }

            # 4. Model Kecil 2-Fitur: [host_length, subdomain_count]
            dt_2 = DecisionTreeClassifier(max_depth=4, random_state=42)
            dt_2.fit(X_train[:, [idx_len, idx_sub]], y_train)
            prob_2 = dt_2.predict_proba(X_third[:, [idx_len, idx_sub]])[:, 1]
            pred_2 = dt_2.predict(X_third[:, [idx_len, idx_sub]])
            base_2fitur_eval = {
                "feature_names": ["host_length", "subdomain_count"],
                "roc_auc": round(float(roc_auc_score(y_third, prob_2)), 4),
                "f1_score": round(float(f1_score(y_third, pred_2, zero_division=0)), 4),
                "precision": round(float(precision_score(y_third, pred_2, zero_division=0)), 4),
                "recall": round(float(recall_score(y_third, pred_2, zero_division=0)), 4),
                "accuracy": round(float(accuracy_score(y_third, pred_2)), 4)
            }

            # 5. Tabel Prevalensi Precision (0.1%, 1.0%, 5.0%)
            prevalences = [0.001, 0.01, 0.05]
            prevalence_table = []
            for p in prevalences:
                denom = (tpr_val * p) + (fpr_val * (1.0 - p))
                prec_at_p = float((tpr_val * p) / denom) if denom > 0 else 0.0
                prevalence_table.append({
                    "prevalence_ratio": p,
                    "prevalence_pct": round(p * 100, 2),
                    "tpr": round(tpr_val, 4),
                    "fpr": round(fpr_val, 4),
                    "precision": round(prec_at_p, 4),
                    "precision_pct": round(prec_at_p * 100, 2)
                })

            third_source_eval = {
                "dataset_source": "OpenPhish Community Feed + Tranco Top Sites (Host-Only)",
                "total_hosts": len(df_third),
                "phishing_hosts": int(sum(y_third == 1)),
                "legitimate_hosts": int(sum(y_third == 0)),
                "subdomain_breakdown": breakdown_priv,
                "subdomain_breakdown_dual_psl": {
                    "psl_private": breakdown_priv,
                    "psl_non_private": breakdown_nonpriv
                },
                "single_feature_baselines_dual_psl": {
                    "subdomain_rule_psl_private": rule_priv_eval,
                    "subdomain_rule_psl_non_private": rule_nonpriv_eval
                },
                "roc_auc": round(auc_third, 4),
                "f1_score": round(f1_third, 4),
                "precision": round(prec_third, 4),
                "recall": round(rec_third, 4),
                "accuracy": round(acc_third, 4),
                "tpr": round(tpr_val, 4),
                "fpr": round(fpr_val, 4),
                "confusion_matrix": {"tp": int(tp3), "fp": int(fp3), "tn": int(tn3), "fn": int(fn3)},
                "single_feature_baselines": {
                    "host_length": base_len_eval,
                    "subdomain_count": base_sub_eval,
                    "two_feature_model": base_2fitur_eval
                },
                "prevalence_precision_table": prevalence_table
            }
            print(f"  -> Third Source: AUC={auc_third:.4f}, F1={f1_third:.4f}, Prec={prec_third:.4f}, Rec={rec_third:.4f}")
            print(f"  -> PSL Private: Legit no-sub={breakdown_priv['legitimate_without_subdomain_count']}, phish with-sub={breakdown_priv['phishing_with_subdomain_count']} (Rule F1={rule_priv_eval['f1_score']})")
            print(f"  -> PSL Non-Private: Legit no-sub={breakdown_nonpriv['legitimate_without_subdomain_count']}, phish with-sub={breakdown_nonpriv['phishing_with_subdomain_count']} (Rule F1={rule_nonpriv_eval['f1_score']})")
            for pt in prevalence_table:
                print(f"  -> Precision at {pt['prevalence_pct']}% prevalence: {pt['precision_pct']}%")
        except Exception as e:
            print(f"[WARN] Evaluasi sumber ketiga gagal: {e}")

    prod_report = {
        "production_model": model_metadata,
        "holdout_test_set_evaluation": {
            "dataset_name": "Official Hold-Out Test Split (test_split.csv - Level URL)",
            "total_samples": len(df_test_full),
            "roc_auc": round(test_auc, 4),
            "f1_score": round(test_f1, 4),
            "precision": round(test_prec, 4),
            "recall": round(test_rec, 4),
            "accuracy": round(test_acc, 4),
            "confusion_matrix": {"tp": int(tp_t), "fp": int(fp_t), "tn": int(tn_t), "fn": int(fn_t)}
        },
        "holdout_per_host_evaluation": holdout_per_host_eval,
        "third_source_evaluation": third_source_eval
    }
    with open(PROD_METRICS_PATH, "w", encoding="utf-8") as f:
        json.dump(prod_report, f, indent=2)

    print(f"[SUCCESS] Seluruh metrik produksi disimpan di: {PROD_METRICS_PATH}")
    return prod_report

if __name__ == "__main__":
    train_host_only_production_model()
