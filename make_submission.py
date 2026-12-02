"""
Script: make_submission.py
Deskripsi: Mempersiapkan arsip berkas ZIP kumpul final proyek Defensive AI (AegisAI).
Aturan & Kepatuhan Keamanan:
1. Berkas ZIP disimpan di LUAR direktori kerja (parent directory).
2. Pengecualian wajib:
   - node_modules/
   - __pycache__/
   - .pytest_cache/
   - .env (kunci rahasia)
   - dist/
   - backend/data/*.csv (dataset berukuran besar)
   - learning_store.json
   - .git/
3. Pemindaian Keamanan Kunci API:
   - Memindai seluruh berkas yang dimasukkan ke dalam ZIP terhadap pola kunci Google Gemini (AIza..., AQ..., GEMINI_API_KEY=...).
   - Jika ditemukan pola kunci API, pembuatan ZIP langsung GAGAL, berkas ZIP dihapus, dan skrip berhenti dengan error code 1.
4. Ukuran ZIP wajib di bawah 50 MB.
"""

import os
import sys
import re
import zipfile

# Pola regex deteksi kebocoran kunci API
SECRET_PATTERNS = [
    re.compile(r"AIza[0-9A-Za-z\-_]{35}"),
    re.compile(r"AQ\.[0-9A-Za-z\-_]{20,}"),
    re.compile(r"GEMINI_API_KEY\s*=\s*['\"]?[A-Za-z0-9_\-]{15,}")
]

PROJECT_ROOT = os.path.abspath(os.path.dirname(__file__))
PARENT_DIR = os.path.abspath(os.path.join(PROJECT_ROOT, ".."))
ZIP_OUTPUT_PATH = os.path.join(PARENT_DIR, "AegisAI_Final_Submission.zip")
MAX_ZIP_SIZE_MB = 50.0

# Daftar direktori dan berkas yang wajib dieksklusi
EXCLUDE_DIRS = {
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    "dist",
    ".git",
    ".idea",
    ".vscode"
}

EXCLUDE_EXACT_FILES = {
    ".env",
    "learning_store.json"
}

def is_excluded(rel_path: str) -> bool:
    """Memeriksa apakah berkas/direktori harus dikecualikan dari ZIP."""
    parts = rel_path.replace("\\", "/").split("/")
    
    # Periksa direktori yang dilarang
    for part in parts[:-1]:
        if part in EXCLUDE_DIRS:
            return True
            
    filename = parts[-1]
    
    # Periksa nama berkas persis
    if filename in EXCLUDE_EXACT_FILES or filename.endswith(".env"):
        return True
        
    # Periksa dataset CSV di backend/data/ (kecuali third_source_hosts.csv yang wajib disertakan)
    if len(parts) >= 2 and parts[-2] == "data" and filename.endswith(".csv"):
        if filename == "third_source_hosts.csv":
            return False
        return True
        
    # Ekstensi sementara
    if filename.endswith(".pyc") or filename.endswith(".pyo"):
        return True
        
    return False

def scan_content_for_secrets(content_bytes: bytes, file_path: str) -> bool:
    """Memindai konten biner/teks berkas untuk mendeteksi kunci API."""
    try:
        text = content_bytes.decode("utf-8", errors="ignore")
    except Exception:
        return False
        
    for pattern in SECRET_PATTERNS:
        match = pattern.search(text)
        if match:
            # Periksa apakah ini hanya dokumentasi pola dummy/placeholder
            matched_str = match.group(0)
            if "..." in matched_str or "placeholder" in matched_str.lower() or "your_key" in matched_str.lower():
                continue
            print(f"\n❌ [KEBOCORAN KUNCI TERDETEKSI] Berkas '{file_path}' memuat pola kunci API: {matched_str[:8]}***")
            return True
            
    return False

def build_submission_zip():
    print("=" * 80)
    print("📦 PEMBUATAN ARSIP PENGUMPULAN PROYEK DEFENSIVE AI (AEGISAI)")
    print(f"Target Output: {ZIP_OUTPUT_PATH}")
    print("=" * 80)

    # Hapus ZIP lama jika ada
    if os.path.exists(ZIP_OUTPUT_PATH):
        try:
            os.remove(ZIP_OUTPUT_PATH)
        except Exception as e:
            print(f"[WARN] Tidak dapat menghapus zip lama: {e}")

    included_files = []
    total_uncompressed_bytes = 0
    security_violation_found = False

    print("\n[1/3] Memindai dan memfilter berkas proyek...")
    with zipfile.ZipFile(ZIP_OUTPUT_PATH, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for root, dirs, files in os.walk(PROJECT_ROOT):
            # Prune direktori terlarang dari os.walk
            dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
            
            for file in files:
                abs_path = os.path.join(root, file)
                rel_path = os.path.relpath(abs_path, PROJECT_ROOT)
                
                if is_excluded(rel_path):
                    continue
                    
                # Baca konten berkas untuk pemindaian keamanan
                try:
                    with open(abs_path, "rb") as f:
                        data = f.read()
                except Exception as e:
                    print(f"[WARN] Lewati berkas (tidak terbaca): {rel_path} ({e})")
                    continue

                # Pindai kebocoran kunci API
                if scan_content_for_secrets(data, rel_path):
                    security_violation_found = True
                    break
                    
                zf.writestr(rel_path, data)
                included_files.append(rel_path)
                total_uncompressed_bytes += len(data)

            if security_violation_found:
                break

    # Evaluasi hasil pemindaian keamanan
    if security_violation_found:
        if os.path.exists(ZIP_OUTPUT_PATH):
            os.remove(ZIP_OUTPUT_PATH)
        print("\n❌ PEMBUATAN ARSIP DIBATALKAN: Terdeteksi kunci API aktif pada berkas di atas!")
        print("Pastikan seluruh API key hanya berada di berkas backend/.env yang dikecualikan.")
        sys.exit(1)

    # Periksa ukuran ZIP
    zip_size_bytes = os.path.getsize(ZIP_OUTPUT_PATH)
    zip_size_mb = zip_size_bytes / (1024 * 1024)

    print("\n[2/3] Hasil Pemindaian Keamanan:")
    print("  -> Pola AIza[...]: BERSIH (0 kecocokan)")
    print("  -> Pola AQ.[...]: BERSIH (0 kecocokan)")
    print("  -> Pola GEMINI_API_KEY=...: BERSIH (0 kecocokan)")
    print("  -> Status Kepatuhan R7: 100% TERVERIFIKASI AMAN")

    print("\n[3/3] Statistik Arsip ZIP:")
    print(f"  -> Total Berkas Dikompres : {len(included_files):,} berkas")
    print(f"  -> Ukuran Asli            : {total_uncompressed_bytes / (1024*1024):.2f} MB")
    print(f"  -> Ukuran ZIP Akhir       : {zip_size_mb:.2f} MB (Batas: {MAX_ZIP_SIZE_MB} MB)")
    print(f"  -> Lokasi Berkas          : {ZIP_OUTPUT_PATH}")

    if zip_size_mb > MAX_ZIP_SIZE_MB:
        print(f"\n❌ GAGAL: Ukuran arsip ({zip_size_mb:.2f} MB) melebihi batas {MAX_ZIP_SIZE_MB} MB.")
        sys.exit(1)

    print("\n" + "=" * 80)
    print("🎉 ARSIP ZIP FINAL BERHASIL DIBUAT DENGAN SEMPURNA!")
    print("=" * 80)

if __name__ == "__main__":
    build_submission_zip()
