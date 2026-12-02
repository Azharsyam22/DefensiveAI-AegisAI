"""
Script: backend/ml/audit_dataset.py
Deskripsi: Audit integritas dan bias struktural dataset URL (PhiUSIIL dan ISCX-URL2016).
Memeriksa per dataset dan per kelas:
  - Jumlah host unik
  - Rasio URL per host
  - Persentase URL yang berbagi host (host duplication/clustering bias)
  - Persentase awalan www.
  - Persentase skema protokol (HTTPS, HTTP, lainnya)
  - Persentase URL yang memiliki path atau query
  - Median dan rata-rata panjang URL
  - 20 contoh acak per kelas
  - Peringatan bias/artefak struktural dataset (Dataset Artifact Detection)
Menyimpan hasil ke: backend/results/dataset_audit.json
"""

import os
import sys
import json
from urllib.parse import urlparse
import pandas as pd
import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from backend.ml.normalization import normalize_url, extract_host_only

DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))
RESULTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "results"))
PHIUSIIL_PATH = os.path.join(DATA_DIR, "PhiUSIIL_Phishing_URL_Dataset.csv")
ISCX_PATH = os.path.join(DATA_DIR, "ISCX_URL2016.csv")
AUDIT_JSON_PATH = os.path.join(RESULTS_DIR, "dataset_audit.json")

def has_www_prefix(url_str: str) -> bool:
    """Mengecek apakah hostname diawali www."""
    raw = str(url_str).strip().lower()
    full = raw if "://" in raw else f"http://{raw}"
    p = urlparse(full)
    host = (p.netloc or p.path.split('/')[0]).split(':')[0]
    return host.startswith("www.")

def detect_scheme(url_str: str) -> str:
    """Mendeteksi skema protokol URL."""
    raw = str(url_str).strip().lower()
    if raw.startswith("https://"):
        return "https"
    elif raw.startswith("http://"):
        return "http"
    elif "://" in raw:
        return raw.split("://")[0]
    return "none"

def has_path_or_query(url_str: str) -> bool:
    """Mengecek apakah URL memiliki path direktori non-kosong atau query parameter."""
    raw = str(url_str).strip()
    full = raw if "://" in raw else f"http://{raw}"
    p = urlparse(full)
    path = p.path.strip()
    query = p.query.strip()
    return bool((path and path != "/") or query)

def audit_single_dataset(name: str, df: pd.DataFrame, url_col: str = "URL", label_col: str = "label") -> dict:
    print(f"\n{'='*70}")
    print(f"📊 AUDIT DATASET: {name} (Total Mentah: {len(df):,} baris)")
    print(f"{'='*70}")

    df_clean = df.dropna(subset=[url_col]).copy()
    df_clean['norm_url'] = df_clean[url_col].astype(str).apply(normalize_url)
    df_clean = df_clean[df_clean['norm_url'] != ""].copy()
    df_clean = df_clean.drop_duplicates(subset=['norm_url']).reset_index(drop=True)
    df_clean['host'] = df_clean[url_col].astype(str).apply(extract_host_only)

    audit_result = {
        "dataset_name": name,
        "total_unique_urls": len(df_clean),
        "total_unique_hosts": int(df_clean['host'].nunique()),
        "classes": {},
        "warnings": []
    }

    # Kelas: 0 = Legitimate / Benign, 1 = Phishing
    classes_info = [
        (0, "Legitimate (Aman)"),
        (1, "Phishing (Berbahaya)")
    ]

    for class_val, class_name in classes_info:
        subset = df_clean[df_clean[label_col] == class_val]
        count = len(subset)
        if count == 0:
            continue

        raw_urls = subset[url_col].astype(str).tolist()
        lengths = [len(u.strip()) for u in raw_urls]

        # 1. Metrik Host & Duplikasi/Klastering
        hosts = subset['host'].tolist()
        unique_hosts_count = int(subset['host'].nunique())
        url_per_host_ratio = round(count / unique_hosts_count, 2) if unique_hosts_count > 0 else 0.0

        vc = subset['host'].value_counts()
        shared_hosts_set = set(vc[vc > 1].index)
        urls_sharing_count = int(subset['host'].isin(shared_hosts_set).sum())
        pct_urls_sharing_host = round((urls_sharing_count / count) * 100, 2) if count > 0 else 0.0

        # 2. Metrik Leksikal Struktural
        www_count = sum(has_www_prefix(u) for u in raw_urls)
        https_count = sum(detect_scheme(u) == "https" for u in raw_urls)
        http_count = sum(detect_scheme(u) == "http" for u in raw_urls)
        path_count = sum(has_path_or_query(u) for u in raw_urls)

        pct_www = round((www_count / count) * 100, 2)
        pct_https = round((https_count / count) * 100, 2)
        pct_http = round((http_count / count) * 100, 2)
        pct_other_scheme = round(((count - https_count - http_count) / count) * 100, 2)
        pct_path = round((path_count / count) * 100, 2)
        median_len = float(np.median(lengths))
        mean_len = round(float(np.mean(lengths)), 2)

        # 20 contoh acak per kelas
        sample_20 = subset[url_col].sample(n=min(20, count), random_state=42).tolist()

        class_audit = {
            "label_value": class_val,
            "label_name": class_name,
            "sample_count": count,
            "percentage_of_dataset": round((count / len(df_clean)) * 100, 2),
            "unique_hosts_count": unique_hosts_count,
            "url_per_host_ratio": url_per_host_ratio,
            "urls_sharing_host_count": urls_sharing_count,
            "pct_urls_sharing_host": pct_urls_sharing_host,
            "pct_www": pct_www,
            "pct_https": pct_https,
            "pct_http": pct_http,
            "pct_other_scheme": pct_other_scheme,
            "pct_with_path_or_query": pct_path,
            "median_url_length": median_len,
            "mean_url_length": mean_len,
            "random_samples_20": sample_20
        }
        audit_result["classes"][str(class_val)] = class_audit

        print(f"\n  --- Kelas: {class_name} (n={count:,}) ---")
        print(f"    * Host Unik: {unique_hosts_count:,} (Rasio: {url_per_host_ratio:.2f} URL/host)")
        print(f"    * URL Berbagi Host: {pct_urls_sharing_host}% ({urls_sharing_count:,}/{count:,} URL)")
        print(f"    * Persentase WWW: {pct_www}% ({www_count:,}/{count:,})")
        print(f"    * Persentase HTTPS: {pct_https}% ({https_count:,}/{count:,})")
        print(f"    * Persentase HTTP: {pct_http}% ({http_count:,}/{count:,})")
        print(f"    * Persentase URL ber-Path/Query: {pct_path}% ({path_count:,}/{count:,})")
        print(f"    * Median Panjang URL: {median_len} karakter (Rata-rata: {mean_len})")

        # Peringatan Klaster Host Ekstrem
        if url_per_host_ratio > 10.0 or pct_urls_sharing_host > 90.0:
            warn_msg = (
                f"[CRITICAL WARNING] Redundansi Host Masif: Pada dataset '{name}', kelas '{class_name}' "
                f"memiliki {count:,} URL namun HANYA berasal dari {unique_hosts_count:,} host unik "
                f"(rasio {url_per_host_ratio:.2f} URL/host; {pct_urls_sharing_host}% URL berbagi host). "
                f"Split acak sederhana tanpa pengelompokan domain akan menyebabkan kebocoran evaluasi masif (data leakage)."
            )
            print(f"\n  ⚠️  {warn_msg}\n")
            audit_result["warnings"].append(warn_msg)

        # Peringatan jika tidak ada URL ber-path
        if pct_path == 0.0:
            warn_msg = (
                f"[CRITICAL WARNING] Artefak Dataset Ditemukan: Pada dataset '{name}', kelas '{class_name}' "
                f"memiliki 0.00% URL ber-path/query! Seluruh sampel berupa domain beranda murni. "
                f"Model ML yang dilatih pada dataset ini rentan mengalami shortcut learning "
                f"(mengasumsikan semua URL dengan path adalah phishing)."
            )
            print(f"\n  ⚠️  {warn_msg}\n")
            audit_result["warnings"].append(warn_msg)

        if pct_www == 100.0:
            warn_msg = (
                f"[WARNING] Artefak Sintaks WWW: Pada dataset '{name}', kelas '{class_name}' "
                f"memiliki 100.00% URL berawalan 'www.'. Ini menciptakan fitur pembeda buatan yang tidak realistis."
            )
            print(f"\n  ⚠️  {warn_msg}\n")
            audit_result["warnings"].append(warn_msg)

    return audit_result

def main():
    os.makedirs(RESULTS_DIR, exist_ok=True)
    all_audits = {}

    # 1. Audit PhiUSIIL
    if os.path.exists(PHIUSIIL_PATH):
        try:
            df_phi = pd.read_csv(PHIUSIIL_PATH, usecols=['URL', 'label'], low_memory=False)
            df_phi['target'] = (df_phi['label'] == 0).astype(int)
            phi_audit = audit_single_dataset("PhiUSIIL", df_phi, url_col="URL", label_col="target")
            all_audits["PhiUSIIL"] = phi_audit
        except Exception as e:
            print(f"[ERROR] Gagal mengaudit PhiUSIIL: {e}")
    else:
        print(f"[WARN] File PhiUSIIL tidak ditemukan di {PHIUSIIL_PATH}.")

    # 2. Audit ISCX-URL2016
    if os.path.exists(ISCX_PATH):
        try:
            df_iscx = pd.read_csv(ISCX_PATH, usecols=['URL', 'label'], low_memory=False)
            df_iscx['target'] = df_iscx['label'].astype(int)
            iscx_audit = audit_single_dataset("ISCX-URL2016", df_iscx, url_col="URL", label_col="target")
            all_audits["ISCX-URL2016"] = iscx_audit
        except Exception as e:
            print(f"[ERROR] Gagal mengaudit ISCX-URL2016: {e}")
    else:
        print(f"[WARN] File ISCX-URL2016 tidak ditemukan di {ISCX_PATH}.")

    with open(AUDIT_JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(all_audits, f, indent=2)

    print(f"\n[SUCCESS] Berkas audit lengkap berhasil disimpan di: {AUDIT_JSON_PATH}")
    return all_audits

if __name__ == "__main__":
    main()
