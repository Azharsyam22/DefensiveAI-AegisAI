"""
Script: backend/ml/download_data.py
Deskripsi: Mengunduh dua dataset patokan keamanan URL:
  1. PhiUSIIL Phishing URL Dataset (UCI ID: 967)
  2. ISCX-URL2016 Dataset (UNB CIC / University of New Brunswick)
ke direktori backend/data/.
"""

import os
import sys
import io
import zipfile
import requests
import pandas as pd

TARGET_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))

# 1. PhiUSIIL Dataset
PHIUSIIL_URL = "https://archive.ics.uci.edu/static/public/967/phiusiil+phishing+url+dataset.zip"
PHIUSIIL_ZIP = os.path.join(TARGET_DIR, "phiusiil_phishing_url_dataset.zip")
PHIUSIIL_CSV = os.path.join(TARGET_DIR, "PhiUSIIL_Phishing_URL_Dataset.csv")

# 2. ISCX-URL2016 Dataset
ISCX_BENIGN_URL = "https://raw.githubusercontent.com/matf-ml/ml19-classifying-spam-urls/master/Benign_list_big_final.csv"
ISCX_PHISH_URL = "https://raw.githubusercontent.com/matf-ml/ml19-classifying-spam-urls/master/phishing_dataset.csv"
ISCX_CSV = os.path.join(TARGET_DIR, "ISCX_URL2016.csv")

def download_phiusiil():
    os.makedirs(TARGET_DIR, exist_ok=True)
    if os.path.exists(PHIUSIIL_CSV) and os.path.getsize(PHIUSIIL_CSV) > 1000000:
        print(f"[INFO] PhiUSIIL CSV sudah ada di: {PHIUSIIL_CSV} ({os.path.getsize(PHIUSIIL_CSV):,} bytes).")
        return PHIUSIIL_CSV

    print(f"[INFO] Mengunduh dataset PhiUSIIL dari: {PHIUSIIL_URL}")
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    with requests.get(PHIUSIIL_URL, headers=headers, stream=True, timeout=60) as r:
        r.raise_for_status()
        with open(PHIUSIIL_ZIP, "wb") as f:
            for chunk in r.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    f.write(chunk)
    
    with zipfile.ZipFile(PHIUSIIL_ZIP, 'r') as zip_ref:
        zip_ref.extractall(TARGET_DIR)

    if os.path.exists(PHIUSIIL_ZIP):
        os.remove(PHIUSIIL_ZIP)
    print(f"[SUCCESS] PhiUSIIL siap: {PHIUSIIL_CSV}")
    return PHIUSIIL_CSV

def download_iscx():
    os.makedirs(TARGET_DIR, exist_ok=True)
    if os.path.exists(ISCX_CSV) and os.path.getsize(ISCX_CSV) > 100000:
        print(f"[INFO] ISCX-URL2016 CSV sudah ada di: {ISCX_CSV} ({os.path.getsize(ISCX_CSV):,} bytes).")
        return ISCX_CSV

    print(f"[INFO] Mengunduh dataset ISCX-URL2016 (Benign & Phishing)...")
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    
    r_b = requests.get(ISCX_BENIGN_URL, headers=headers, timeout=30)
    r_b.raise_for_status()
    df_b = pd.read_csv(io.StringIO(r_b.text), header=None, names=['URL'])
    df_b['label'] = 0  # 0: Legitimate / Benign

    r_p = requests.get(ISCX_PHISH_URL, headers=headers, timeout=30)
    r_p.raise_for_status()
    df_p = pd.read_csv(io.StringIO(r_p.text), header=None, names=['URL'])
    df_p['label'] = 1  # 1: Phishing

    df_iscx = pd.concat([df_b, df_p], ignore_index=True)
    df_iscx.to_csv(ISCX_CSV, index=False)
    print(f"[SUCCESS] ISCX-URL2016 siap: {ISCX_CSV} ({len(df_iscx):,} entri).")
    return ISCX_CSV

def main():
    download_phiusiil()
    download_iscx()

if __name__ == "__main__":
    main()
