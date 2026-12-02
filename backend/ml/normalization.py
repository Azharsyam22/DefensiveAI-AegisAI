"""
Module: backend/ml/normalization.py
Deskripsi: Fungsi kanonikal bersama untuk normalisasi string URL.
Digunakan di seluruh siklus: deduplikasi dataset, audit, ekstraksi fitur,
pelatihan, pengujian, dan inferensi aplikasi produksi.

Spesifikasi Normalisasi URL Kanonikal:
1. Strip karakter whitespace di awal dan akhir.
2. Konversi ke huruf kecil (lowercase).
3. Buang skema protokol (http://, https://, ftp://, dll.) jika ada.
4. Buang awalan 'www.' dari hostname jika ada.
5. Buang trailing slash ('/') di akhir URL jika ada.
"""

import re
from urllib.parse import urlparse
from typing import Tuple

def normalize_url(url: str) -> str:
    """
    Menormalkan string URL ke format kanonikal tunggal.
    Contoh:
      - 'HTTPS://WWW.Google.com/' -> 'google.com'
      - 'http://tokopedia.com/promo/' -> 'tokopedia.com/promo'
      - 'https://www.unsil.ac.id/profil/sejarah' -> 'unsil.ac.id/profil/sejarah'
    """
    if not url:
        return ""
    
    # 1. Strip whitespace
    cleaned = str(url).strip()
    if not cleaned:
        return ""
    
    # 2. Lowercase
    cleaned = cleaned.lower()
    
    # 3. Buang skema (scheme://)
    cleaned = re.sub(r"^[a-zA-Z][a-zA-Z0-9+\-.]*://", "", cleaned)
    
    # 4. Buang awalan www. dari hostname
    # Pastikan hanya membuang 'www.' yang berada di awal hostname (bukan di dalam path)
    if cleaned.startswith("www."):
        cleaned = cleaned[4:]
    
    # 5. Buang trailing slash di akhir URL
    cleaned = cleaned.rstrip("/")
    
    return cleaned

def extract_host_and_path(norm_url: str) -> Tuple[str, str]:
    """
    Memisahkan URL ternormalisasi menjadi host (domain/IP/port) dan path/query.
    Karena skema sudah dibuang, pemisah pertama adalah '/' atau '?' atau '#'.
    """
    if not norm_url:
        return "", ""
    
    # Temukan pemisah pertama antara host dan path/query
    match = re.search(r"[/?#]", norm_url)
    if match:
        split_idx = match.start()
        host = norm_url[:split_idx]
        path_query = norm_url[split_idx:]
    else:
        host = norm_url
        path_query = ""
    
    return host, path_query

def extract_host_only(url: str) -> str:
    """
    Mengambil komponen host ternormalisasi saja dari URL mentah atau ternormalisasi.
    """
    norm = normalize_url(url)
    host, _ = extract_host_and_path(norm)
    return host
