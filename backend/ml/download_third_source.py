"""
Script: backend/ml/download_third_source.py
Deskripsi: Pengunduh dan kurator dataset sumber ketiga (OpenPhish Community Feed + Tranco Top Sites).
Aturan Ketat (Item 3 Audit Metodologi):
1. Menggunakan tldextract dengan Public Suffix List (PSL) lengkap termasuk domain privat/hosting publik.
2. Mengecualikan setiap host yang registered domain-nya telah ada di data latih (PhiUSIIL + ISCX-URL2016).
3. Melaporkan jumlah host yang dikecualikan secara transparan.
4. Untuk platform hosting gratis/UGC (pages.dev, square.site, blogspot, github.io, dll.), dihitung per proyek (subdomain unik).
5. Aturan R6: Jika download dibatasi/offline, gunakan cache lokal yang ada, laporkan status apa adanya.
"""

import os
import sys
import io
import json
import zipfile
import requests
import pandas as pd
import tldextract
from datetime import datetime
from typing import Dict, Any, Set, Tuple

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from backend.ml.normalization import extract_host_only

DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))
RESULTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "results"))
THIRD_SOURCE_CSV = os.path.join(DATA_DIR, "third_source_hosts.csv")
STATUS_JSON = os.path.join(RESULTS_DIR, "third_source_status.json")
PHIUSIIL_CSV = os.path.join(DATA_DIR, "PhiUSIIL_Phishing_URL_Dataset.csv")
ISCX_CSV = os.path.join(DATA_DIR, "ISCX_URL2016.csv")

OPENPHISH_URL = "https://openphish.com/feed.txt"
TRANCO_ZIP_URL = "https://tranco-list.eu/top-1m.csv.zip"

# Ekstraktor PSL lengkap termasuk domain privat
TLD_EXTRACTOR = tldextract.TLDExtract(include_psl_private_domains=True)

# Platform hosting gratis / UGC di mana registered domain harus dihitung per proyek (subdomain pengguna)
FREE_HOSTING_PLATFORMS = {
    "weeblysite.com", "weebly.com", "000webhostapp.com", "github.io", "pages.dev",
    "workers.dev", "web.app", "firebaseapp.com", "blogspot.com", "wordpress.com",
    "duckdns.org", "square.site", "netlify.app", "vercel.app", "wixsite.com",
    "azurewebsites.net", "appspot.com", "myqcloud.com", "cloudfront.net", "fastly.net",
    "medium.com", "tumblr.com", "glitch.me", "surge.sh", "myshopify.com"
}

def get_project_or_registered_domain(host: str) -> str:
    """
    Mengekstrak unit identitas domain:
    - Untuk domain reguler: registered domain (eTLD+1).
    - Untuk platform hosting gratis/UGC: dihitung per proyek pengguna (subdomain unik).
    """
    if not host:
        return ""
    host_clean = host.lower().strip()
    ext = TLD_EXTRACTOR(f"http://{host_clean}")
    base_reg = f"{ext.domain}.{ext.suffix}".lower() if ext.suffix else ext.domain.lower()
    
    # Periksa apakah domain merupakan bagian dari platform hosting gratis
    for fh in FREE_HOSTING_PLATFORMS:
        if base_reg == fh or host_clean.endswith("." + fh):
            # Proyek unik adalah keseluruhan hostname
            return host_clean
            
    return base_reg if base_reg else host_clean

def load_training_registered_domains() -> Set[str]:
    """Membaca seluruh host unik data latih (PhiUSIIL + ISCX) dan memetakan ke registered domain / proyek."""
    train_projects: Set[str] = set()
    
    # 1. PhiUSIIL
    if os.path.exists(PHIUSIIL_CSV):
        try:
            df_phi = pd.read_csv(PHIUSIIL_CSV, usecols=['URL'], low_memory=False)
            for u in df_phi['URL'].dropna():
                h = extract_host_only(str(u))
                if h:
                    proj = get_project_or_registered_domain(h)
                    if proj:
                        train_projects.add(proj)
        except Exception as e:
            print(f"[WARN] Gagal membaca URL PhiUSIIL untuk filter domain: {e}")

    # 2. ISCX-URL2016
    if os.path.exists(ISCX_CSV):
        try:
            df_iscx = pd.read_csv(ISCX_CSV, usecols=['URL'], low_memory=False)
            for u in df_iscx['URL'].dropna():
                h = extract_host_only(str(u))
                if h:
                    proj = get_project_or_registered_domain(h)
                    if proj:
                        train_projects.add(proj)
        except Exception as e:
            print(f"[WARN] Gagal membaca URL ISCX untuk filter domain: {e}")

    print(f"[INFO] Teridentifikasi {len(train_projects):,} unit registered domain/proyek unik di data latih.")
    return train_projects

def filter_third_source_hosts(df_raw: pd.DataFrame, train_projects: Set[str]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Menyaring dataset sumber ketiga untuk memastikan:
    - Tidak ada host yang registered domain-nya overlap dengan data latih.
    - Menghitung per proyek untuk platform hosting gratis.
    """
    excluded_rows = []
    kept_rows = []
    
    for _, row in df_raw.iterrows():
        host = str(row["host"]).strip()
        proj = get_project_or_registered_domain(host)
        source = str(row.get("source", "Unknown"))
        label = int(row.get("label", 0))
        
        if proj in train_projects:
            excluded_rows.append({"host": host, "project": proj, "source": source, "label": label})
        else:
            kept_rows.append(row)
            
    df_clean = pd.DataFrame(kept_rows).drop_duplicates(subset=["host"]).reset_index(drop=True)
    
    stats = {
        "total_raw_hosts": len(df_raw),
        "excluded_train_domain_count": len(excluded_rows),
        "excluded_by_source": {
            "OpenPhish": sum(1 for x in excluded_rows if x["source"] == "OpenPhish"),
            "Tranco": sum(1 for x in excluded_rows if x["source"] == "Tranco")
        },
        "remaining_unseen_hosts": len(df_clean),
        "remaining_phishing_count": int(sum(df_clean["label"] == 1)),
        "remaining_legitimate_count": int(sum(df_clean["label"] == 0)),
        "psl_private_domains_enabled": True
    }
    return df_clean, stats

def attempt_download_third_source() -> dict:
    """Mengunduh feed segar atau memvalidasi cache lokal dengan filtrasi registered domain data latih."""
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(RESULTS_DIR, exist_ok=True)
    
    status_report: Dict[str, Any] = {
        "timestamp": datetime.now().isoformat(),
        "status": "failed",
        "phishing_count": 0,
        "legitimate_count": 0,
        "total_unique_hosts": 0,
        "excluded_train_domain_count": 0,
        "phishing_source": OPENPHISH_URL,
        "legitimate_source": TRANCO_ZIP_URL,
        "error_message": None,
        "notes": ""
    }
    
    phish_hosts = set()
    legit_hosts = set()
    
    # 1. Unduh Phishing dari OpenPhish
    print("[INFO] Mencoba mengunduh feed phishing publik (OpenPhish)...")
    try:
        r_phish = requests.get(OPENPHISH_URL, timeout=12, headers={"User-Agent": "AegisDefensiveAI-Academic/1.0"})
        if r_phish.status_code == 200:
            lines = [line.strip() for line in r_phish.text.splitlines() if line.strip()]
            for u in lines:
                h = extract_host_only(u)
                if h:
                    phish_hosts.add(h)
            print(f"  -> Berhasil mengunduh {len(phish_hosts)} host phishing unik dari OpenPhish.")
        else:
            print(f"  -> Unduhan OpenPhish HTTP {r_phish.status_code}. Memeriksa cache lokal...")
    except Exception as e:
        print(f"  -> Akses OpenPhish terkendala ({e}). Memeriksa cache lokal...")

    # 2. Unduh Legitimate Hosts dari Tranco ZIP
    print("[INFO] Mencoba mengunduh daftar host sah (Tranco Top 1M)...")
    try:
        r_tranco = requests.get(TRANCO_ZIP_URL, timeout=15, headers={"User-Agent": "AegisDefensiveAI-Academic/1.0"}, allow_redirects=True)
        if r_tranco.status_code == 200:
            with zipfile.ZipFile(io.BytesIO(r_tranco.content)) as z:
                first_file = z.namelist()[0]
                with z.open(first_file) as f:
                    count_loaded = 0
                    for raw_line in f:
                        line = raw_line.decode('utf-8', errors='ignore').strip()
                        if not line:
                            continue
                        parts = line.split(',')
                        domain_name = parts[1] if len(parts) > 1 else parts[0]
                        h = extract_host_only(domain_name)
                        if h and h not in phish_hosts:
                            legit_hosts.add(h)
                            count_loaded += 1
                            if count_loaded >= 5000:
                                break
            print(f"  -> Berhasil mengekstrak {len(legit_hosts)} host sah unik dari Tranco Top Sites.")
    except Exception as e:
        print(f"  -> Akses Tranco terkendala ({e}). Memeriksa cache lokal...")

    # 3. Kumpulkan baris data
    rows = []
    if len(phish_hosts) > 50 and len(legit_hosts) > 50:
        for h in phish_hosts:
            rows.append({"host": h, "label": 1, "source": "OpenPhish"})
        for h in legit_hosts:
            rows.append({"host": h, "label": 0, "source": "Tranco"})
        df_raw = pd.DataFrame(rows)
    elif os.path.exists(THIRD_SOURCE_CSV):
        print(f"[INFO] Memuat cache dataset sumber ketiga dari: {THIRD_SOURCE_CSV}")
        df_raw = pd.read_csv(THIRD_SOURCE_CSV)
    else:
        df_raw = pd.DataFrame(columns=["host", "label", "source"])

    if len(df_raw) > 100:
        # Muat daftar proyek/registered domain latih untuk dekontaminasi leakage
        train_projects = load_training_registered_domains()
        df_clean, stats = filter_third_source_hosts(df_raw, train_projects)
        
        # Simpan dataset non-overlap terkurasi
        df_clean.to_csv(THIRD_SOURCE_CSV, index=False)
        
        status_report["status"] = "success"
        status_report["phishing_count"] = stats["remaining_phishing_count"]
        status_report["legitimate_count"] = stats["remaining_legitimate_count"]
        status_report["total_unique_hosts"] = stats["remaining_unseen_hosts"]
        status_report["excluded_train_domain_count"] = stats["excluded_train_domain_count"]
        status_report["excluded_by_source"] = stats["excluded_by_source"]
        status_report["file_path"] = THIRD_SOURCE_CSV
        status_report["notes"] = (
            f"Sumber ketiga berhasil disaring menggunakan tldextract (PSL lengkap). "
            f"Sebanyak {stats['excluded_train_domain_count']} host dieksklusi karena registered domain-nya telah ada di data latih."
        )
        print(f"[SUCCESS] {status_report['notes']}")
        print(f"  -> Host Tersedia: {len(df_clean):,} (Phish: {stats['remaining_phishing_count']}, Legit: {stats['remaining_legitimate_count']})")
    else:
        status_report["status"] = "tidak_dikerjakan_gagal_unduh"
        status_report["notes"] = "Sumber ketiga tidak tersedia secara memadai."

    with open(STATUS_JSON, "w", encoding="utf-8") as f:
        json.dump(status_report, f, indent=2)

    return status_report

if __name__ == "__main__":
    attempt_download_third_source()
