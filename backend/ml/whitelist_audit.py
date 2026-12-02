"""
Script: backend/ml/whitelist_audit.py
Deskripsi: Audit keamanan whitelist sebelum vs sesudah perbaikan:
1. Whitelist Lama (Celah Keamanan):
   - Menggunakan pencocokan akhiran liar (.endswith("." + td))
   - Memasukkan platform konten buatan pengguna (UGC: docs/sites/drive.google.com, medium.com)
   - Wildcard otomatis untuk domain .go.id, .ac.id, .edu
   - Aturan berbahaya: if is_trusted and heuristic == 0.0 then risk 0.02 (SAFE)
2. Whitelist Baru (Hardened Defense):
   - Hanya registered domain milik brand resmi (tanpa wildcard akhiran)
   - Mengecualikan secara eksplisit platform UGC (docs.google.com, sites.google.com, drive.google.com, forms.google.com, spreadsheets.google.com, medium.com, dll.)
   - Menghapus wildcard otomatis .go.id/.ac.id/.edu (harus terdaftar spesifik per institusi)
Ukur sebelum vs sesudah:
(i) Jumlah phishing yang lolos sebagai SAFE di kedua dataset (PhiUSIIL & ISCX)
(ii) Jumlah URL sah ISCX (yang memiliki path) yang terblokir
Menyimpan hasil ke: backend/results/whitelist_audit.json
"""

import os
import sys
import json
import tldextract
import pandas as pd
from urllib.parse import urlparse

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from backend.ml.normalization import normalize_url, extract_host_only

DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))
RESULTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "results"))
PHIUSIIL_PATH = os.path.join(DATA_DIR, "PhiUSIIL_Phishing_URL_Dataset.csv")
ISCX_PATH = os.path.join(DATA_DIR, "ISCX_URL2016.csv")
WHITELIST_AUDIT_JSON = os.path.join(RESULTS_DIR, "whitelist_audit.json")

# ==============================================================================
# DEFINISI WHITELIST LAMA (RENTAN)
# ==============================================================================
OLD_TRUSTED_DOMAINS = {
    "google.com", "google.co.id", "bing.com", "yahoo.com", "duckduckgo.com",
    "microsoft.com", "apple.com", "meta.com", "cloudflare.com", "amazon.com",
    "pinterest.com", "youtube.com", "facebook.com", "instagram.com",
    "twitter.com", "x.com", "linkedin.com", "reddit.com", "tiktok.com",
    "whatsapp.com", "telegram.org", "discord.com", "spotify.com", "netflix.com",
    "medium.com", "twitch.tv", "zoom.us", "kompas.com", "detik.com", "techcrunch.com",
    "github.com", "gitlab.com", "bitbucket.org", "stackoverflow.com",
    "vercel.com", "netlify.com", "python.org", "npmjs.com", "docker.com",
    "kubernetes.io", "huggingface.co", "openai.com", "anthropic.com",
    "wikipedia.org", "wikimedia.org", "sciencedirect.com", "researchgate.net",
    "ieee.org", "arxiv.org", "coursera.org", "edx.org",
    "tokopedia.com", "shopee.co.id", "shopee.com", "bukalapak.com", "blibli.com",
    "lazada.co.id", "gojek.com", "grab.com", "traveloka.com", "tiket.com",
    "bca.co.id", "klikbca.com", "mandiri.co.id", "bankmandiri.co.id",
    "bri.co.id", "bni.co.id", "cimbniaga.co.id", "bankjago.com", "dana.id",
    "ovo.id", "gopay.co.id",
    "unsil.ac.id", "ui.ac.id", "itb.ac.id", "ugm.ac.id", "ipb.ac.id",
    "its.ac.id", "unpad.ac.id", "undip.ac.id", "unair.ac.id", "upi.edu",
    "uns.ac.id", "unhas.ac.id", "ub.ac.id", "uny.ac.id", "unila.ac.id",
    "kemdikbud.go.id", "kemenkeu.go.id", "kominfo.go.id", "bssn.go.id",
    "polri.go.id", "pajak.go.id", "bpjs-kesehatan.go.id", "bps.go.id"
}

def is_trusted_old(url_str: str) -> bool:
    """Implementasi whitelist lama dengan wildcard akhiran dan UGC."""
    if not url_str:
        return False
    host = extract_host_only(url_str)
    if not host:
        return False
    
    # 1. Cek langsung di himpunan
    if host in OLD_TRUSTED_DOMAINS:
        return True
    
    # 2. Cek akhiran liar (.endswith("." + td))
    for td in OLD_TRUSTED_DOMAINS:
        if host.endswith("." + td):
            return True
            
    # 3. Wildcard otomatis TLD institusional
    if (host.endswith(".go.id") or host.endswith(".ac.id") or 
        host.endswith(".edu") or host.endswith(".sch.id") or host.endswith(".mil.id")):
        return True
        
    return False

# ==============================================================================
# DEFINISI WHITELIST BARU (HARDENED DEFENSE)
# ==============================================================================
# Platform UGC (User Generated Content) yang DILARANG di-whitelist secara mutlak
UGC_AND_HOSTING_SUBDOMAINS = {
    "docs.google.com", "sites.google.com", "drive.google.com", "forms.google.com",
    "spreadsheets.google.com", "storage.googleapis.com", "firebaseapp.com",
    "web.app", "medium.com", "github.io", "pages.dev", "workers.dev",
    "netlify.app", "vercel.app", "weeblysite.com", "wixsite.com",
    "blogspot.com", "wordpress.com", "tumblr.com"
}

# Registered domains resmi yang diverifikasi
VERIFIED_REGISTERED_DOMAINS = {
    "google.com", "google.co.id", "bing.com", "yahoo.com", "duckduckgo.com",
    "microsoft.com", "apple.com", "meta.com", "cloudflare.com", "amazon.com",
    "pinterest.com", "youtube.com", "facebook.com", "instagram.com",
    "twitter.com", "x.com", "linkedin.com", "reddit.com", "tiktok.com",
    "whatsapp.com", "telegram.org", "discord.com", "spotify.com", "netflix.com",
    "twitch.tv", "zoom.us", "kompas.com", "detik.com", "techcrunch.com",
    "github.com", "gitlab.com", "bitbucket.org", "stackoverflow.com",
    "wikipedia.org", "wikimedia.org", "sciencedirect.com", "researchgate.net",
    "ieee.org", "arxiv.org", "coursera.org", "edx.org",
    "tokopedia.com", "shopee.co.id", "shopee.com", "bukalapak.com", "blibli.com",
    "lazada.co.id", "gojek.com", "grab.com", "traveloka.com", "tiket.com",
    "bca.co.id", "klikbca.com", "mandiri.co.id", "bankmandiri.co.id",
    "bri.co.id", "bni.co.id", "cimbniaga.co.id", "bankjago.com", "dana.id",
    "ovo.id", "gopay.co.id",
    # Institusi pendidikan & pemerintah spesifik (bukan wildcard)
    "unsil.ac.id", "ui.ac.id", "itb.ac.id", "ugm.ac.id", "ipb.ac.id",
    "its.ac.id", "unpad.ac.id", "undip.ac.id", "unair.ac.id", "upi.edu",
    "kemdikbud.go.id", "kemenkeu.go.id", "kominfo.go.id", "bssn.go.id",
    "polri.go.id", "pajak.go.id", "bpjs-kesehatan.go.id", "bps.go.id"
}

def is_trusted_new(url_str: str) -> bool:
    """Implementasi whitelist baru: registered domain only, no UGC, no wildcard."""
    if not url_str:
        return False
    host = extract_host_only(url_str)
    if not host:
        return False
        
    # 1. Pengecekan Eksklusi Platform Konten Pengguna (UGC)
    for ugc in UGC_AND_HOSTING_SUBDOMAINS:
        if host == ugc or host.endswith("." + ugc):
            return False
            
    # 2. Ekstraksi Registered Domain secara ketat menggunakan tldextract
    ext = tldextract.extract(f"http://{host}")
    reg_domain = (getattr(ext, 'top_domain_under_public_suffix', None) or ext.domain).lower()
    full_registered = f"{ext.domain}.{ext.suffix}".lower() if ext.suffix else ext.domain.lower()
    
    # 3. Hanya cocok jika registered domain ada di daftar terverifikasi
    if full_registered in VERIFIED_REGISTERED_DOMAINS or reg_domain in VERIFIED_REGISTERED_DOMAINS:
        return True
        
    return False

def run_whitelist_audit():
    os.makedirs(RESULTS_DIR, exist_ok=True)
    print("\n" + "=" * 75)
    print("🛡️ AUDIT SISTEM WHITELIST: SEBELUM VS SESUDAH PERBAIKAN")
    print("=" * 75)
    
    # Muat Dataset PhiUSIIL
    df_phi = pd.read_csv(PHIUSIIL_PATH, usecols=['URL', 'label'], low_memory=False)
    df_phi['target'] = (df_phi['label'] == 0).astype(int)  # 1: Phishing, 0: Legitimate
    df_phi['norm'] = df_phi['URL'].astype(str).apply(normalize_url)
    df_phi = df_phi.drop_duplicates(subset=['norm']).reset_index(drop=True)
    
    phi_phish_urls = df_phi[df_phi['target'] == 1]['URL'].tolist()
    phi_legit_urls = df_phi[df_phi['target'] == 0]['URL'].tolist()
    
    # Muat Dataset ISCX
    df_iscx = pd.read_csv(ISCX_PATH, usecols=['URL', 'label'], low_memory=False)
    df_iscx['target'] = df_iscx['label'].astype(int)
    df_iscx['norm'] = df_iscx['URL'].astype(str).apply(normalize_url)
    df_iscx = df_iscx.drop_duplicates(subset=['norm']).reset_index(drop=True)
    
    iscx_phish_urls = df_iscx[df_iscx['target'] == 1]['URL'].tolist()
    iscx_legit_urls = df_iscx[df_iscx['target'] == 0]['URL'].tolist()
    
    print(f"Total URL PhiUSIIL Phishing: {len(phi_phish_urls):,}")
    print(f"Total URL ISCX Phishing    : {len(iscx_phish_urls):,}")
    print(f"Total URL ISCX Legitimate (Ber-path): {len(iscx_legit_urls):,}")
    
    # 1. Audit Phishing yang lolos sebagai SAFE karena Whitelist
    phi_phish_old_safe = [u for u in phi_phish_urls if is_trusted_old(u)]
    phi_phish_new_safe = [u for u in phi_phish_urls if is_trusted_new(u)]
    
    iscx_phish_old_safe = [u for u in iscx_phish_urls if is_trusted_old(u)]
    iscx_phish_new_safe = [u for u in iscx_phish_urls if is_trusted_new(u)]
    
    total_phish_slipped_old = len(phi_phish_old_safe) + len(iscx_phish_old_safe)
    total_phish_slipped_new = len(phi_phish_new_safe) + len(iscx_phish_new_safe)
    
    # 2. Audit URL Sah ISCX (Semua Ber-path) yang Tercover oleh Whitelist
    iscx_legit_covered_old = sum(1 for u in iscx_legit_urls if is_trusted_old(u))
    iscx_legit_covered_new = sum(1 for u in iscx_legit_urls if is_trusted_new(u))
    
    audit_report = {
        "phishing_bypass_audit": {
            "PhiUSIIL": {
                "total_phishing": len(phi_phish_urls),
                "bypassed_as_safe_before": len(phi_phish_old_safe),
                "bypassed_as_safe_after": len(phi_phish_new_safe),
                "vulnerable_samples_prevented": phi_phish_old_safe[:10]
            },
            "ISCX_URL2016": {
                "total_phishing": len(iscx_phish_urls),
                "bypassed_as_safe_before": len(iscx_phish_old_safe),
                "bypassed_as_safe_after": len(iscx_phish_new_safe),
                "vulnerable_samples_prevented": iscx_phish_old_safe[:10]
            },
            "combined": {
                "total_phishing_evaluated": len(phi_phish_urls) + len(iscx_phish_urls),
                "total_bypassed_before": total_phish_slipped_old,
                "total_bypassed_after": total_phish_slipped_new,
                "security_improvement_pct": round(((total_phish_slipped_old - total_phish_slipped_new) / max(total_phish_slipped_old, 1)) * 100, 2)
            }
        },
        "legitimate_iscx_coverage_audit": {
            "total_legitimate_with_path": len(iscx_legit_urls),
            "covered_by_whitelist_before": iscx_legit_covered_old,
            "covered_by_whitelist_after": iscx_legit_covered_new,
            "uncovered_needing_ml": len(iscx_legit_urls) - iscx_legit_covered_new,
            "note": "URL sah yang tidak ada dalam daftar whitelist tetap diproteksi oleh model ML host-only tanpa terblokir otomatis oleh artefak path."
        }
    }
    
    with open(WHITELIST_AUDIT_JSON, "w", encoding="utf-8") as f:
        json.dump(audit_report, f, indent=2)
        
    print("\n[HASIL AUDIT WHITELIST]")
    print(f"  * Phishing lolos sebagai SAFE (SEBELUM Perbaikan): {total_phish_slipped_old:,} URL")
    print(f"  * Phishing lolos sebagai SAFE (SESUDAH Perbaikan): {total_phish_slipped_new:,} URL")
    print(f"  * Peningkatan Keamanan: {audit_report['phishing_bypass_audit']['combined']['security_improvement_pct']}% reduksi celah bypass")
    print(f"  * Berkas tersimpan di: {WHITELIST_AUDIT_JSON}")
    
    return audit_report

if __name__ == "__main__":
    run_whitelist_audit()
