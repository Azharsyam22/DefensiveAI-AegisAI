"""
Script: make_handoff.py
Deskripsi: Menyiapkan paket handoff lengkap untuk anggota tim AegisAI di C:\\Vscode\\handoff\\,
memindai kebocoran kunci rahasia, dan mengompres menjadi AegisAI_Handoff.zip (< 25 MB).
"""

import os
import sys
import shutil
import re
import zipfile

PROJECT_ROOT = os.path.abspath(os.path.dirname(__file__))
PARENT_DIR = os.path.abspath(os.path.join(PROJECT_ROOT, ".."))
HANDOFF_DIR = os.path.join(PARENT_DIR, "handoff")
HANDOFF_ZIP_PATH = os.path.join(PARENT_DIR, "AegisAI_Handoff.zip")

# Pola regex deteksi kebocoran kunci API
SECRET_PATTERNS = [
    re.compile(r"AIza[0-9A-Za-z\-_]{35}"),
    re.compile(r"AQ\.[0-9A-Za-z\-_]{20,}"),
    re.compile(r"GEMINI_API_KEY\s*=\s*['\"]?[A-Za-z0-9_\-]{15,}")
]

BACA_DULU_CONTENT = """# 00_BACA_DULU: Panduan Cepat Penggunaan Paket Handoff AegisAI

Halo rekan tim **AegisAI**! 👋

Paket berkas ini dipersiapkan khusus agar kalian dapat melanjutkan penulisan **Artikel PKM-AI**, **Laporan Akhir Mata Kuliah Keamanan Informasi (Topik 1: Defensive AI)**, dan **Naskah Video Presentasi & Demo** menggunakan asisten AI pilihan kalian masing-masing (seperti ChatGPT, Claude, atau Gemini).

---

## 🚀 Cara Cepat Memakai di Obrolan AI (ChatGPT / Claude / Gemini)

Kalian tidak perlu membaca kode program dari nol! Cukup ikuti langkah berikut:

1. **Gunakan berkas bundel gabungan:**
   Unggah berkas `SEMUA_DOKUMEN.md` (atau salin isinya) langsung ke obrolan AI kalian sebagai konteks dasar utama. Berkas tersebut sudah merangkum Laporan Akhir, Metodologi, Draf Outline PKM-AI, dan Kumpulan Tabel Metrik Resmi.
2. **Kirim Prompt Awal (System / User Prompt) yang Disarankan:**

### 📝 Contoh Prompt untuk Penulisan Artikel PKM-AI:
```text
Halo AI, saya melampirkan berkas konteks penelitian mahasiswa 'AegisAI' (Topik: Defensive AI, deteksi phishing). 
Tolong bantu saya menyusun artikel ilmiah PKM-AI lengkap (Pendahuluan, Tinjauan Pustaka, Metode, Hasil dan Pembahasan, Kesimpulan) sesuai format Simbelmawa.
ATURAN KERAS:
1. Gunakan HANYA angka metrik yang tercantum di dokumen terlampir (terutama tables.md). Dilarang mengarang angka metrik baru.
2. Fokuskan kebaruan penelitian (novelty) pada: audit kritis kerentanan 'shortcut learning' pada benchmark populer (PhiUSIIL dan ISCX-URL2016), evaluasi zero domain leakage, dan pemulihan generalisasi menggunakan model Host-Only (19 fitur).
3. Sitasi yang boleh dipakai: Prasad & Chandra (2023) untuk PhiUSIIL dan Mamun dkk. (2016) untuk ISCX. Klaim literatur lain beri tanda [SITASI DIPERLUKAN].
4. Jangan klaim model ini 100% sempurna atau tanpa kelemahan. Sebutkan keterbatasan base-rate fallacy dan bias sumber ketiga secara transparan.
```

### 🎬 Contoh Prompt untuk Penyusunan Naskah Video Presentasi (5–7 Menit):
```text
Halo AI, saya melampirkan berkas konteks proyek 'AegisAI'. Tolong bantu saya menyusun naskah video presentasi dan demo (durasi 5-7 menit) untuk tugas akhir kuliah Keamanan Informasi.
Struktur yang diinginkan:
1. Menit 0-1: Hook masalah phishing di Indonesia dan paradoks klaim akurasi AI 99%.
2. Menit 1-2.5: Pembongkaran fenomena 'shortcut learning' (bukti empiris regex baseline vs ML).
3. Menit 2.5-4.5: Solusi arsitektur 3 lapis AegisAI dan demo antarmuka (rujuk file di folder screenshots/).
4. Menit 4.5-5.5: Fitur komplementer (Prompt Guard, IDS, Payload, Security Advisor LLM).
5. Menit 5.5-6.5: Kejujuran ilmiah (keterbatasan base-rate fallacy dan kesimpulan).
Sertakan panduan visual (apa yang ditampilkan di layar sesuai nama berkas di screenshots/) dan dialog lisan per adegan.
```

---

## ⚠️ Aturan Penting: Apa yang Boleh dan Dilarang Diubah

### ❌ DILARANG KERAS:
1. **Dilarang Mengarang / Mengubah Angka Metrik:** Seluruh angka metrik (Akurasi, ROC-AUC, F1, Precision, Recall, jumlah sampel) **wajib 100% persis** dengan yang tercantum di `tables.md` atau `HANDOFF_KONTEKS.md`. Dilarang membulatkan atau mengarang angka baru demi membuat proyek tampak "lebih unggul".
2. **Dilarang Mengarang Referensi/Sitasi:** Hanya Prasad & Chandra (2023) dan Mamun dkk. (2016) yang valid sebagai sitasi langsung. Klaim lain wajib ditandai `[SITASI DIPERLUKAN]`.
3. **Dilarang Klaim Superioritas Mutlak:** Jangan gunakan kata-kata berlebihan seperti *"sistem sempurna"*, *"akurasi mutlak 100%"*, atau *"terbukti secara kausal"*. Gunakan frasa ilmiah objektif: *"menunjukkan"*, *"konsisten dengan hipotesis"*, atau *"berhasil memulihkan transferabilitas di atas tingkat acak"*.
4. **Dilarang Memasukkan Kunci API Rahasia:** Jangan pernah menempelkan API key Gemini atau token pribadi ke dalam dokumen publik, slide, atau rekaman video.

### ✔️ DIPERBOLEHKAN / DIANJURKAN:
1. Memperbaiki tata bahasa, alur kalimat, transisi paragraf, dan kohesi tulisan bahasa Indonesia.
2. Menyesuaikan format tata letak, margin, font, dan template sesuai pedoman resmi PKM-AI Belmawa atau panduan format dosen.
3. Membagi peran narator / presenter dalam pembuatan video kelompok.
4. Menambahkan tangkapan layar dari folder `screenshots/` dan grafik dari `grafik/` ke dalam laporan atau salindia (slide) presentasi.

---
*Semangat menyelesaikan tugas akhir dan proposal PKM-AI tim AegisAI! 🛡️*
"""

INDEX_CONTENT = """# INDEX: Katalog Berkas Paket Handoff AegisAI

Dokumen ini memuat manifest lengkap seluruh isi paket handoff proyek **AegisAI (Defensive AI)**.

```
handoff/
├── 00_BACA_DULU.md                       <- PANDUAN CEPAT: Cara pakai paket di AI Chat & prompt siap pakai
├── INDEX.md                              <- Berkas ini (katalog & struktur direktori)
├── SEMUA_DOKUMEN.md                      <- Bundel teks lengkap (Laporan + Metodologi + PKM + Tabel)
│
├── dokumen/                              <- Berkas dokumentasi teknis & akademik individual
│   ├── HANDOFF_KONTEKS.md                <- Dokumen inti: arsitektur, shortcut learning, dual PSL, panduan tim
│   ├── LAPORAN_AKHIR.md                  <- Laporan akhir lengkap proyek Keamanan Informasi (Defensive AI)
│   ├── METHODOLOGY.md                    <- Dokumentasi metodologi eksperimen, audit data, dan formulasi fitur
│   ├── PKM_AI_OUTLINE.md                 <- Draf outline & kerangka artikel ilmiah PKM-AI Simbelmawa
│   ├── VIDEO_DEMO_SCRIPT.md              <- Draf naskah video presentasi & demonstrasi produk
│   └── tables.md                         <- Kumpulan 7 tabel hasil eksperimen resmi (otomatis dari backend/results)
│
├── screenshots/                          <- 12 Tangkapan layar antarmuka pengguna (UI) resmi
│   ├── SCREENSHOTS_INDEX.md              <- Katalog resolusi, tema, deskripsi, dan input pengujian UI
│   ├── 01_phishing_safe_result.png       <- Pemeriksa Tautan: Hasil aman (unsil.ac.id)
│   ├── 02_phishing_threat_result.png     <- Pemeriksa Tautan: Ancaman terdeteksi (phishing bank mandiri)
│   ├── 03_prompt_guard_threat.png        <- Pelindung Chatbot: Deteksi jailbreak / prompt injection
│   ├── 04_ids_analyzer_result.png        <- Analisis Log Jaringan: Deteksi SQL Injection pada web log
│   ├── 05_payload_inspector_result.png   <- Analisis Skrip: Deobfuscation & decode PowerShell Base64
│   ├── 06_security_advisor_chat.png      <- Asisten Keamanan: Dialog konsultasi LLM berbasis NIST/OWASP
│   ├── 07_security_advisor_local_fallback.png <- Asisten Keamanan: Guardrail penolakan sopan topik non-keamanan
│   ├── 08_evaluation_lab_desktop.png     <- Evaluasi Model: Tampilan desktop lengkap (toggle URL/Host)
│   ├── 09_mobile_responsive_375px.png    <- Tampilan Responsif Ponsel (375px)
│   ├── 10_tablet_responsive_768px.png    <- Tampilan Responsif Tablet (768px)
│   ├── 11_dark_mode_phishing.png         <- Tema Gelap: Pemeriksa Tautan
│   └── 12_dark_mode_evaluation.png       <- Tema Gelap: Laboratorium Evaluasi Model
│
├── grafik/                               <- Visualisasi performa model (kurva evaluasi)
│   ├── roc_curve.png                     <- Kurva ROC (Receiver Operating Characteristic)
│   ├── precision_recall_curve.png        <- Kurva Precision-Recall
│   ├── confusion_matrix.png              <- Confusion Matrix (Matriks Kebingungan)
│   └── feature_importance.png            <- Distribusi bobot kepentingan fitur (Random Forest)
│
└── dokumen_dosen/                        <- Folder khusus berkas acuan pengajar
    └── README_TAMBAHKAN.md               <- Petunjuk untuk menaruh silabus/rubrik penilaian/format dosen
```

---

## 📌 Deskripsi Peran Masing-Masing Berkas Utama

1. **`00_BACA_DULU.md`**:  
   Harus dibaca pertama kali oleh setiap anggota tim. Berisi panduan praktis dan template prompt siap pakai untuk dimasukkan ke ChatGPT/Claude/Gemini.
2. **`HANDOFF_KONTEKS.md`**:  
   Ringkasan komprehensif (3-4 halaman) yang merangkum esensi ilmiah proyek: mengapa shortcut learning terjadi, bagaimana dual PSL memengaruhi evaluasi subdomain, dan bagaimana arsitektur 3 lapis bekerja.
3. **`tables.md`**:  
   Satu-satunya sumber kebenaran (*single source of truth*) untuk seluruh angka metrik. Seluruh tabel di dokumen ini diekstraksi langsung dari hasil eksekusi program.
4. **`SEMUA_DOKUMEN.md`**:  
   Penggabungan dokumen akademik dalam satu berkas berformat markdown bersih agar mudah diunggah sekaligus (*single-file upload*) ke antarmuka AI chat.
5. **`screenshots/` & `grafik/`**:  
   Aset visual beresolusi tinggi yang siap disisipkan ke dalam berkas Microsoft Word/PDF laporan akhir, slide PowerPoint presentasi, atau bahan video demo.
"""

README_DOSEN_CONTENT = """# Folder Dokumen Dosen / Pedoman Akademik

Silakan letakkan berkas-berkas acuan resmi dari dosen pengampu di folder ini jika ada, seperti:
1. **Silabus atau Kontrak Kuliah** Keamanan Informasi.
2. **Rubrik Penilaian** Final Project Topik 1 (Defensive AI).
3. **Format / Template Resmi Laporan** yang diwajibkan oleh program studi atau dosen pengampu.
4. **Pedoman Teknis PKM-AI** resmi dari Simbelmawa Kemdikbudristek (tahun berjalan).

---
*Folder ini sengaja disediakan agar seluruh tim memiliki satu tempat terpusat untuk menyimpan regulasi penilaian akademik.*
"""

def clean_doc_paths(text: str) -> str:
    """Mengonversi path gambar atau tautan menjadi path relatif terhadap folder handoff."""
    # Ganti rujukan docs/screenshots/ menjadi ../screenshots/
    text = text.replace("docs/screenshots/", "../screenshots/")
    text = text.replace("backend/results/", "../grafik/")
    return text

def build_handoff():
    print("=" * 80)
    print("🚀 MENYIAPKAN PAKET HANDOFF TIM AEGISAI")
    print(f"Direktori Target: {HANDOFF_DIR}")
    print("=" * 80)

    # 1. Bersihkan folder handoff jika sudah ada
    if os.path.exists(HANDOFF_DIR):
        print(f"[1/8] Membersihkan folder handoff lama...")
        shutil.rmtree(HANDOFF_DIR)
    
    os.makedirs(HANDOFF_DIR, exist_ok=True)
    dokumen_dir = os.path.join(HANDOFF_DIR, "dokumen")
    screenshots_dir = os.path.join(HANDOFF_DIR, "screenshots")
    grafik_dir = os.path.join(HANDOFF_DIR, "grafik")
    dosen_dir = os.path.join(HANDOFF_DIR, "dokumen_dosen")

    os.makedirs(dokumen_dir, exist_ok=True)
    os.makedirs(screenshots_dir, exist_ok=True)
    os.makedirs(grafik_dir, exist_ok=True)
    os.makedirs(dosen_dir, exist_ok=True)

    # 2. Tulis 00_BACA_DULU.md & INDEX.md
    print("[2/8] Menulis 00_BACA_DULU.md dan INDEX.md...")
    with open(os.path.join(HANDOFF_DIR, "00_BACA_DULU.md"), "w", encoding="utf-8") as f:
        f.write(BACA_DULU_CONTENT.strip() + "\n")
    with open(os.path.join(HANDOFF_DIR, "INDEX.md"), "w", encoding="utf-8") as f:
        f.write(INDEX_CONTENT.strip() + "\n")
    with open(os.path.join(dosen_dir, "README_TAMBAHKAN.md"), "w", encoding="utf-8") as f:
        f.write(README_DOSEN_CONTENT.strip() + "\n")

    # 3. Salin berkas dokumen & bersihkan path
    print("[3/8] Menyalin berkas dokumen teknis ke dokumen/...")
    doc_sources = [
        "LAPORAN_AKHIR.md",
        "METHODOLOGY.md",
        "PKM_AI_OUTLINE.md",
        "VIDEO_DEMO_SCRIPT.md",
        "tables.md",
        "HANDOFF_KONTEKS.md"
    ]
    docs_text_bundle = []
    
    for doc in doc_sources:
        src_path = os.path.join(PROJECT_ROOT, "docs", doc)
        dst_path = os.path.join(dokumen_dir, doc)
        if os.path.exists(src_path):
            with open(src_path, "r", encoding="utf-8") as f:
                content = f.read()
            cleaned = clean_doc_paths(content)
            with open(dst_path, "w", encoding="utf-8") as f:
                f.write(cleaned)
            print(f"  -> {doc} berhasil disalin ({len(cleaned):,} karakter)")
        else:
            print(f"  [WARN] Berkas tidak ditemukan: {src_path}")

    # 4. Bangun SEMUA_DOKUMEN.md
    print("[4/8] Membuat bundel SEMUA_DOKUMEN.md...")
    bundle_order = ["LAPORAN_AKHIR.md", "METHODOLOGY.md", "PKM_AI_OUTLINE.md", "tables.md"]
    bundle_parts = [
        "# SEMUA DOKUMEN UTAMA PROYEK AEGISAI (DEFENSIVE AI) [DRAFT]\n",
        "> **Bundel teks lengkap gabungan Laporan Akhir, Metodologi, Outline PKM-AI, dan Tabel Hasil Resmi.**\n",
        "> *Gunakan berkas ini untuk diunggah langsung ke antarmuka AI Chat (ChatGPT / Claude / Gemini).*\n\n"
    ]
    for b_doc in bundle_order:
        p = os.path.join(dokumen_dir, b_doc)
        if os.path.exists(p):
            with open(p, "r", encoding="utf-8") as f:
                c = f.read()
            bundle_parts.append(f"\n\n{'='*80}\n# BERKAS: {b_doc}\n{'='*80}\n\n")
            bundle_parts.append(c)
    
    full_bundle_str = "".join(bundle_parts)
    bundle_size_kb = len(full_bundle_str.encode("utf-8")) / 1024.0
    print(f"  Ukuran SEMUA_DOKUMEN.md: {bundle_size_kb:.2f} KB")

    if bundle_size_kb <= 150.0:
        single_bundle_path = os.path.join(HANDOFF_DIR, "SEMUA_DOKUMEN.md")
        with open(single_bundle_path, "w", encoding="utf-8") as f:
            f.write(full_bundle_str)
        print(f"  SEMUA_DOKUMEN.md berhasil dibuat ({bundle_size_kb:.2f} KB <= 150 KB).")
    else:
        print(f"  [INFO] Ukuran > 150 KB. Memecah menjadi SEMUA_DOKUMEN_1.md dan SEMUA_DOKUMEN_2.md...")
        part1 = "".join(bundle_parts[:4]) # Header + LAPORAN_AKHIR + METHODOLOGY
        part2 = "".join(bundle_parts[4:]) # PKM_AI_OUTLINE + tables
        with open(os.path.join(HANDOFF_DIR, "SEMUA_DOKUMEN_1.md"), "w", encoding="utf-8") as f:
            f.write(part1)
        with open(os.path.join(HANDOFF_DIR, "SEMUA_DOKUMEN_2.md"), "w", encoding="utf-8") as f:
            f.write(part2)

    # 5. Salin tangkapan layar
    print("[5/8] Menyalin 12 tangkapan layar resmi...")
    src_ss_dir = os.path.join(PROJECT_ROOT, "docs", "screenshots")
    if os.path.exists(src_ss_dir):
        for item in os.listdir(src_ss_dir):
            if item.endswith(".png") or item == "SCREENSHOTS_INDEX.md":
                shutil.copy2(os.path.join(src_ss_dir, item), os.path.join(screenshots_dir, item))
                print(f"  -> Salin screenshot: {item}")

    # 6. Salin grafik hasil
    print("[6/8] Menyalin visualisasi grafik evaluasi...")
    src_res_dir = os.path.join(PROJECT_ROOT, "backend", "results")
    chart_names = ["roc_curve.png", "precision_recall_curve.png", "confusion_matrix.png", "feature_importance.png"]
    for ch in chart_names:
        ch_src = os.path.join(src_res_dir, ch)
        if os.path.exists(ch_src):
            shutil.copy2(ch_src, os.path.join(grafik_dir, ch))
            print(f"  -> Salin grafik: {ch}")
        else:
            print(f"  [WARN] Grafik tidak ditemukan: {ch}")

    # 7. Pemindaian Keamanan Kunci Rahasia
    print("\n[7/8] Memindai seluruh isi paket handoff terhadap pola kunci API...")
    leak_detected = False
    for root, _, files in os.walk(HANDOFF_DIR):
        for f in files:
            fp = os.path.join(root, f)
            rel = os.path.relpath(fp, HANDOFF_DIR)
            try:
                with open(fp, "rb") as rf:
                    content = rf.read()
                text = content.decode("utf-8", errors="ignore")
                for pat in SECRET_PATTERNS:
                    match = pat.search(text)
                    if match:
                        matched_str = match.group(0)
                        if "..." in matched_str or "placeholder" in matched_str.lower() or "your_key" in matched_str.lower():
                            continue
                        print(f"❌ [KEBOCORAN KUNCI] {rel} mengandung pola kunci API: {matched_str[:8]}***")
                        leak_detected = True
            except Exception as e:
                print(f"[WARN] Gagal membaca {rel}: {e}")

    if leak_detected:
        print("\n❌ PEMINDAIAN GAGAL: Terdeteksi kunci rahasia dalam paket handoff! Handoff dibatalkan.")
        sys.exit(1)
    else:
        print("  ✅ Hasil Pindai: BERSIH. Tidak ditemukan pola kunci API (AIza..., AQ..., GEMINI_API_KEY).")

    # 8. Kompres menjadi AegisAI_Handoff.zip
    print("\n[8/8] Mengompresi paket menjadi AegisAI_Handoff.zip...")
    if os.path.exists(HANDOFF_ZIP_PATH):
        try:
            os.remove(HANDOFF_ZIP_PATH)
        except Exception:
            pass

    with zipfile.ZipFile(HANDOFF_ZIP_PATH, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for root, _, files in os.walk(HANDOFF_DIR):
            for file in files:
                abs_f = os.path.join(root, file)
                rel_f = os.path.relpath(abs_f, HANDOFF_DIR)
                zf.write(abs_f, arcname=rel_f)

    zip_size_mb = os.path.getsize(HANDOFF_ZIP_PATH) / (1024.0 * 1024.0)
    print(f"  ✅ ZIP Berhasil Dibuat: {HANDOFF_ZIP_PATH}")
    print(f"  Ukuran ZIP Handoff: {zip_size_mb:.2f} MB (Batas: < 25 MB)")
    if zip_size_mb > 25.0:
        print(f"  ❌ GAGAL: Ukuran ZIP melebihi batas 25 MB!")
        sys.exit(1)
    else:
        print(f"  🎉 Ukuran memenuhi target (< 25 MB).")

if __name__ == "__main__":
    build_handoff()
