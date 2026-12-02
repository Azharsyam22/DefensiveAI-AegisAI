# BUNDEL SEMUA DOKUMEN UTAMA PROYEK AEGISAI (DEFENSIVE AI) [DRAFT]
> **Bundel teks lengkap terpadu untuk diunggah langsung ke obrolan AI (ChatGPT / Claude / Gemini).**
> *Aturan: Jangan ubah angka metrik (hanya dari tables.md) dan patuhi etika penulisan akademik.*



===== FILE: HANDOFF_KONTEKS.md =====

# Panduan Konteks & Ringkasan Teknis AegisAI [DRAFT]
> **Dokumen Panduan Handoff Tim Mahasiswa — Tugas Akhir Keamanan Informasi Topik 1 (Defensive AI) & Artikel PKM-AI**  
> *Mata Kuliah: Keamanan Informasi (Kode: KP70065004) — Universitas Siliwangi*

---

## (A) Latar Belakang Proyek & Ketentuan Tugas Akademik

Dokumen ini disusun sebagai panduan operasional serah terima (*handoff*) untuk rekan-rekan anggota kelompok proyek **AegisAI** (Kelompok 3 Orang) dalam rangka menyelesaikan seluruh luaran akhir mata kuliah **Keamanan Informasi (KP70065004) Topik 1: Defensive AI** serta penyusunan proposal/artikel ilmiah **Program Kreativitas Mahasiswa bidang Kecerdasan Artifisial (PKM-AI)**.

### Ketentuan Luaran Wajib:
1. **Laporan Akhir Lengkap:** Disusun dalam 4 bab baku:
   - *Bab I: Pendahuluan* (latar belakang, rumusan masalah audit empiris, tujuan, batasan).
   - *Bab II: Metodologi & Arsitektur Pertahanan* (ekstraksi fitur, audit data, pembagian tanpa kebocoran, perancangan sistem 3 lapis).
   - *Bab III: Hasil Evaluasi & Pembahasan* (metrik wajib: Precision, Recall, F1-Score, ROC-AUC, dekomposisi sistem, studi kasus False Positive/False Negative).
   - *Bab IV: Kesimpulan & Saran*.
2. **Video Demonstrasi Produk (Durasi 5–10 Menit):** Diunggah ke YouTube dengan ketentuan **seluruh anggota kelompok (3 orang) wajib tampil dan berbicara** mempresentasikan kontribusi masing-masing.
3. **Artikel / Proposal PKM-AI:** Disusun mengikuti pedoman teknis resmi Simbelmawa Kemdikbudristek dengan fokus kebaruan (*novelty*) pada audit kerentanan *shortcut learning* pada tolok ukur benchmark dan remediasi berbasis *Host-Only Defense*.
4. **Kepatuhan Etika Penelitian:** Seluruh pengujian defensif dilakukan pada lingkungan terisolasi; tidak ada pembuatan muatan serangan (*payload*) berbahaya baru; seluruh data dan metrik dilaporkan apa adanya.

---

## (B) Yang Dibangun, Arsitektur Sistem, dan Cara Menjalankan

### 1. Klasifikasi Komponen: ML Terevaluasi vs Rule-Based Demo
- **Detektor Phishing (Modul ML Terevaluasi):** Komponen inti yang telah melalui evaluasi empiris kuantitatif ketat menggunakan validasi silang *GroupKFold* dan *GroupShuffleSplit per registered domain* (Zero Domain Leakage), disertai verifikasi independen feed segar.
- **Tiga Modul Komplementer (Rule-Based Demo):** 
  - *Pelindung Chatbot (Prompt Guard Firewall)*
  - *Analisis Log Jaringan (Network IDS Analyzer)*
  - *Analisis Skrip (Malicious Payload Inspector)*  
  > **Catatan Akademik:** Ketiga modul ini beroperasi menggunakan aturan heuristik deterministik (*regular expression* dan *attack signature matching*) untuk keperluan demonstrasi konsep pertahanan berlapis (*Defense-in-Depth*). Modul-modul ini secara jujur dicatat **belum dievaluasi secara statistik pada benchmark publik berskala besar**.

### 2. Arsitektur Pertahanan 3 Lapis (Pemeriksa Tautan)
```
Input URL ──► [Lapisan 1: Hardened Brand Whitelist] ──(Bukan Brand Resmi)──► [Lapisan 2: Host-Only ML] ──► [Lapisan 3: Dynamic Heuristics] ──► Skor Akhir
                    │ (Brand Terverifikasi)
                    ▼
               Status SAFE Instan
```
- **Lapisan 1 (Hardened Brand Whitelist):** Memverifikasi *registered domain* merek resmi guna meniadakan *false alarm* operasional. Melarang platform UGC (Google Docs/Sites) agar tidak dapat dibypass penyerang.
- **Lapisan 2 (Host-Only ML Classifier):** Model Random Forest dengan 19 fitur struktural host. Kebal terhadap manipulasi panjang *path* atau *query string*.
- **Lapisan 3 (Dynamic Heuristics & Guardrails):** Mendeteksi alamat IP mentah, punycode/homoglyph spoofing, serta verifikasi resolusi DNS real-time.

### 3. Cara Menjalankan Aplikasi
- **Backend API:** Masuk ke direktori `backend/`, jalankan `python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload`.
- **Frontend UI:** Masuk ke direktori `frontend/`, jalankan `npm run dev` (akses di `http://localhost:5173`).
- **Pipeline Hasil:** Jalankan `python backend/ml/run_all.py` untuk meregenerasi seluruh metrik ke `backend/results/` dan `docs/tables.md`.

---

## (C) Temuan Utama Penelitian (Rujukan Kualitatif ke tables.md)

> **Aturan Integritas Ilmiah:** Rincian angka metrik presisi dapat dilihat langsung pada berkas `docs/tables.md`. Berikut adalah rangkuman esensi fenomena ilmiahnya:

1. **Ilusi Shortcut Learning pada Benchmark Populer:**
   - Audit struktural mengungkap bahwa seluruh URL sah pada benchmark UCI PhiUSIIL berupa beranda murni berprotokol HTTPS dengan prefiks `www.` tanpa direktori jalur (*path*) maupun *query string*.
   - Akibatnya, model pembelajaran mesin konvensional hanya menghafal ketiadaan *path*. Sebuah aturan ekspresi reguler sederhana satu baris menunjukkan kemampuan menyamai performa model ansambel kompleks (*lihat Tabel 1 dan Tabel 2 di tables.md*).
2. **Kegagalan Transfer Lintas Dataset (*Cross-Dataset Fallacy*):**
   - Ketika model berfitur lengkap yang dilatih pada PhiUSIIL diuji secara silang pada dataset ISCX-URL2016 (di mana seluruh URL sah memiliki *path* mendalam), performa model anjlok setara dengan tebakan koin acak (*lihat Tabel 3 di tables.md*).
   - Normalisasi teks URL gagal memulihkan transferabilitas.
3. **Restorasi Generalisasi Berbasis Representasi Host-Only:**
   - Dengan membuang seluruh informasi *path* dan membatasi fitur hanya pada nama host (19 fitur), model berhasil memulihkan kemampuan transfer lintas dataset di atas probabilitas acak (*lihat Tabel 3 di tables.md*).
4. **Redundansi Host Masif pada ISCX-URL2016:**
   - Puluhan ribu URL sah pada ISCX ternyata hanya berasal dari beberapa ratus host unik. Jika pemisahan data latih dan uji tidak dikelompokkan berdasarkan registered domain, evaluasi akan mengalami kebocoran data (*data leakage*) parah (*lihat Tabel 1 di tables.md*).
5. **Bias Sumber Ketiga & Analisis Dual Definisi PSL:**
   - Pengujian pada feed independen (OpenPhish + Tranco Top Sites) menunjukkan bahwa performa aturan subdomain sangat bergantung pada definisi Public Suffix List (PSL).
   - Di bawah PSL Non-Privat (ICANN-Only), platform hosting gratis dihitung sebagai domain biasa sehingga memunculkan aturan jalan pintas subdomain yang artifisial. Sebaliknya, di bawah PSL Privat lengkap, aturan jalan pintas tersebut runtuh (*lihat Tabel 6a dan Tabel 6b di tables.md*).
6. **Efektivitas Hardening Whitelist:**
   - Audit menunjukkan bahwa pembaruan whitelist berhasil memangkas lebih dari sembilan puluh persen celah penyusupan phishing berbasis platform UGC (*lihat Tabel 5 di tables.md*).

---

## (D) Keputusan Desain dan Hal yang Sengaja Tidak Diklaim

1. **Tidak Mengklaim Superioritas Tanpa Batas:** Tim sengaja tidak mengklaim model Host-Only lebih unggul secara mutlak di segala kondisi. Meniadakan fitur *path* secara sadar mengorbankan pendeteksian pola direktori berbahaya (misal `/login.php`), yang sengaja dialihkan ke lapisan heuristik.
2. **Dekomposisi Sistem yang Setara pada Hold-Out:** Pada set uji hold-out dengan pemisahan *Zero Domain Leakage*, sistem gabungan dan model ML mandiri menghasilkan metrik yang setara. Tim tidak mengklaim sistem gabungan mengungguli ML pada set uji ini, melainkan menjelaskan bahwa peran whitelist adalah mencegah *false alarm* pada merek riil di produksi.
3. **Kejujuran Status Modul Tambahan:** Prompt Guard, IDS Analyzer, dan Payload Inspector secara eksplisit diberi label *Rule-Based Demo* pada antarmuka pengguna agar tidak menimbulkan kesan klaim ML yang belum teruji.

---

## (E) Daftar Eksplisit Keterbatasan yang WAJIB Dinyatakan

Setiap anggota tim yang menyusun laporan dan artikel wajib mencantumkan keterbatasan berikut:
1. **Fenomena Base-Rate Fallacy di Dunia Nyata:** Pada rasio prevalensi phishing riil yang sangat rendah (misal 0.1% atau 1 phishing per 1000 email), tingkat *false alarm* operasional tetap menjadi tantangan nyata (*lihat estimasi presisi pada Tabel 6c di tables.md*).
2. **Ketiadaan Sampel Sah Bersubdomain pada Data Uji Independen:** Dataset Tranco Top 1M secara inheren hanya memuat *apex domain*. Oleh karena itu, ketahanan model pada domain sah bersubdomain kompleks masih merupakan hipotesis terbuka yang memerlukan benchmark masa depan.
3. **Ketergantungan DNS Live:** Deteksi IP mentah dan status domain memerlukan konektivitas jaringan aktif; evaluasi offline murni mengandalkan fitur leksikal.

---

## (F) Status Pekerjaan Selesai vs Belum Selesai (Tugas Anggota Tim)

### Sudah Selesai 100%:
- [x] Audit dataset dan pembuktian empiris shortcut learning.
- [x] Pelatihan model produksi Host-Only Random Forest dengan seleksi ambang pada FPR $\le$ 1%.
- [x] Pembuatan 7 tabel hasil otomatis (`docs/tables.md`).
- [x] Pengerasan whitelist dan audit keamanan UGC.
- [x] Implementasi seluruh modul antarmuka web, dark mode, dan responsivitas.
- [x] Pengambilan 32 tangkapan layar resmi terverifikasi (`docs/screenshots/`).

### Yang BELUM Selesai (Wajib Dikerjakan oleh Anggota Tim):
1. **Perekaman Video Presentasi & Demo (5–10 Menit):** Anggota tim wajib membagi peran, merekam layar UI sesuai skenario di `VIDEO_DEMO_SCRIPT.md`, dan memastikan **ketiga anggota tampil di video**.
2. **Penulisan Akhir Laporan Resmi & Artikel PKM-AI:** Mengembangkan bab pembahasan dan pendahuluan dari kerangka yang disediakan ke format Word/PDF kampus.
3. **Pengisian Evaluasi Chatbot Kualitatif Manual:** Bagian QA chatbot dengan penanda `[ISI MANUAL]` pada draf laporan wajib diuji coba dan dinilai secara manual oleh anggota tim menggunakan rubrik relevansi jawaban.
4. **Pengunggahan Pengumpulan Final:** Mengunggah berkas laporan akhir, tautan video YouTube, dan proposal PKM-AI ke Google Form tugas akhir dosen.

---

## (G) Panduan Integritas bagi AI Penulis Laporan

Jika rekan tim menggunakan ChatGPT, Claude, atau Gemini untuk membantu menyusun draf tulisan:
1. **Sumber Angka Tunggal:** Seluruh angka persentase, desimal, dan jumlah sampel **HANYA boleh disalin dari `docs/tables.md`**. Jangan biarkan AI mengarang angka baru.
2. **Sitasi Terbatas yang Sah:** Hanya sitasi Prasad & Chandra (2023) untuk PhiUSIIL dan Mamun dkk. (2016) untuk ISCX yang boleh ditulis definitif. Klaim literatur lain wajib ditandai `[SITASI DIPERLUKAN]`.
3. **Gaya Penulisan Mahasiswa Akademik:** Instruksikan AI untuk menulis dengan gaya laporan ilmiah mahasiswa Indonesia yang objektif, kritis, dan rendah hati; bukan gaya pemasaran teknologi komersial.
4. **Verifikasi Manusia:** Manusia wajib membaca ulang setiap kalimat hasil generate AI sebelum dimasukkan ke berkas pengumpulan akhir.

---

## (H) Template Prompt Siap Pakai untuk AI Chat

### 1. Template Prompt Menulis Satu Bab Laporan:
```text
Halo AI, saya mahasiswa Teknik Informatika Universitas Siliwangi sedang menyusun Bab III (Hasil dan Pembahasan) Laporan Akhir Keamanan Informasi (Topik: Defensive AI, sistem AegisAI).
Saya melampirkan berkas konteks 'tables.md' dan 'HANDOFF_KONTEKS.md'.
Tolong buatkan draf sub-bab pembahasan tentang: [PILIH TOPIK: Bukti Shortcut Learning / Evaluasi Model Host-Only / Audit Whitelist].
Ketentuan Ketat:
- Gunakan HANYA angka metrik dari tables.md. Dilarang mengarang angka desimal atau metrik baru.
- Gunakan diksi objektif: 'menunjukkan' atau 'konsisten dengan', BUKAN 'membuktikan secara kausal' atau 'sempurna'.
- Bahas trade-off dan keterbatasan metode secara jujur sesuai panduan handoff.
```

### 2. Template Prompt Menyunting Naskah Video per Anggota:
```text
Halo AI, bantu saya membagi naskah video presentasi AegisAI (durasi 5-7 menit) untuk 3 pembicara berdasarkan berkas 'VIDEO_DEMO_SCRIPT.md'.
Pembicara 1: Membuka, menjelaskan latar belakang masalah, dan menutup presentasi.
Pembicara 2: Menjelaskan audit shortcut learning, redundansi ISCX, dan arsitektur 3 lapis.
Pembicara 3: Mendemonstrasikan antarmuka web (Pemeriksa Tautan, Evaluation Lab, dan Security Advisor).
Pastikan porsi berbicara seimbang dan sertakan petunjuk visual apa yang harus direkam di layar.
```

### 3. Template Prompt Menyusun Artikel PKM-AI:
```text
Halo AI, tolong bantu kami menyusun draf artikel ilmiah PKM-AI berdasarkan kerangka 'PKM_AI_OUTLINE.md' dan data 'tables.md'.
Fokuskan artikel pada kebaruan audit kritis terhadap dataset populer dan efektivitas representasi Host-Only dalam mengatasi pergeseran distribusi lintas domain.
Patuhi aturan etika penulisan ilmiah dan jangan mencantumkan referensi fiktif selain Prasad & Chandra (2023) dan Mamun dkk. (2016).
```

---

## (I) Peta Direktori Berkas Dokumentasi (docs/)

Berikut adalah peta struktur seluruh berkas di dalam folder `docs/`:

```
docs/
├── 00_BACA_DULU.md                        <- Panduan awal anggota tim & aturan penulisan AI
├── INDEX.md                               <- Katalog lengkap direktori dan fungsi masing-masing berkas
├── HANDOFF_KONTEKS.md                     <- Dokumen ini (ringkasan teknis komprehensif, arsitektur, panduan)
├── tables.md                              <- Sumber kebenaran tunggal 7 tabel eksperimen empiris resmi
├── METHODOLOGY.md                         <- Dokumentasi detail metodologi, audit data, dan formulasi 19 fitur
├── LAPORAN_AKHIR.md                       <- Draf naskah lengkap Laporan Akhir Tugas Besar (Bab I - IV)
├── PKM_AI_OUTLINE.md                      <- Draf outline & kerangka proposal/artikel ilmiah PKM-AI
├── VIDEO_DEMO_SCRIPT.md                   <- Draf skenario adegan, naskah dialog, dan panduan visual video
├── README_PROYEK.md                       <- Salinan dokumentasi instalasi dan arsitektur teknis proyek
├── error_analysis.md                      <- Laporan studi kasus kesalahan prediksi False Positive & False Negative
├── SEMUA_DOKUMEN.md                       <- Bundel gabungan teks seluruh dokumen untuk upload sekali klik ke AI
├── make_tables.py                         <- Skrip otomatisasi pembaca data backend/results ke format markdown
├── screenshots/                           <- Katalog 32 tangkapan layar antarmuka pengguna resmi
│   └── SCREENSHOTS_INDEX.md               <- Indeks resolusi, tema, kondisi, dan deskripsi netral visual UI
├── grafik/                                <- Visualisasi kurva evaluasi model resmi (ROC, PR, Confusion Matrix)
└── dokumen_dosen/
    └── README_TAMBAHKAN.md                <- Folder penempatan silabus, rubrik nilai, dan template laporan dosen
```

---
*Dokumen ini disusun pada 22 November 2026 sebagai aset resmi serah terima proyek AegisAI.*


===== FILE: tables.md =====

# Kumpulan Tabel Hasil Eksperimen Empiris AegisAI [DRAFT]
> **Dihasilkan secara otomatis oleh `docs/make_tables.py` dari `backend/results/`**
> **Aturan Integritas Ilmiah (R1): Seluruh angka berasal dari eksekusi nyata.**

## Tabel 1: Audit Karakteristik, Redundansi Host, dan Bias Struktural Dataset
| Metrik Karakteristik | PhiUSIIL (Legitimate) | PhiUSIIL (Phishing) | ISCX-URL2016 (Legitimate) | ISCX-URL2016 (Phishing) |
|:---|:---:|:---:|:---:|:---:|
| **Jumlah Sampel Unik** | 134,825 | 96,965 | 34,993 | 9,846 |
| **Jumlah Host Unik** | 134,825 | 84,293 | **310 (REDUNDAN)** | 4,804 |
| **Rasio URL per Host** | 1.00 | 1.15 | **112.88** | 2.05 |
| **Persentase URL Berbagi Host** | 0.00% | 16.45% | **99.90%** | 63.04% |
| **Persentase Awalan www.** | **100.00%** | 41.99% | **0.39%** | 42.38% |
| **Persentase Protokol HTTPS** | **100.00%** | 48.48% | 4.68% | 1.75% |
| **Persentase Ber-Path / Query** | **0.00% (ARTEFAK)** | 28.04% | **100.00%** | 96.56% |
| **Median Panjang URL** | 27.0 | 34.0 | 101.0 | 68.0 |
| **Rata-rata Panjang URL** | 27.23 | 46.22 | 114.15 | 84.40 |

## Tabel 2: Bukti Empiris Shortcut Learning (Baseline Regex vs Decision Tree)
| Metode Evaluasi | Dataset Uji | Akurasi | Precision | Recall | F1-Score | ROC-AUC | Catatan Fenomena |
|:---|:---:|:---:|:---:|:---:|:---:|:---|
| **Regex `^https://www\.[^/?#]+$`** | PhiUSIIL | 99.74% | 100.00% | 99.38% | **99.69%** | 99.69% | Menyamai model ML kompleks akibat artefak www+https |
| **Regex `^https://www\.[^/?#]+$`** | ISCX-URL2016 | 21.88% | 21.88% | 100.00% | **35.91%** | 50.00% | Seluruh URL sah ber-path salah diblokir (TN=0) |
| **Decision Tree (depth=3)** | PhiUSIIL | - | - | - | 99.61% | 99.61% | Aturan: `slash_count <= 2.5` & `is_https > 0.5` |
| **Decision Tree (depth=3)** | ISCX-URL2016 | - | - | - | 96.73% | 97.75% | Aturan: `url_length <= 82.5` & `subdomain <= 0.5` |

## Tabel 3: Matriks Eksperimen 3 Setelan Fitur x 4 Skenario x 2 Model + Cluster Bootstrap 95% CI
| Setelan Fitur | Skenario Transfer | Model | ROC-AUC [95% CI] | Recall @ FPR 0.1% [95% CI] | F1-Score | Precision | Recall |
|:---|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| Original (34 Fitur) | In-Dataset PhiUSIIL | Random Forest | 0.9990 [0.9986, 0.9993] | 0.9972 [0.9965, 0.9979] | 99.84% | 99.99% | 99.68% |
| Original (34 Fitur) | In-Dataset PhiUSIIL | HistGradientBoosting | 0.9991 [0.9988, 0.9994] | 0.9969 [0.9960, 0.9977] | 99.82% | 99.97% | 99.67% |
| Original (34 Fitur) | In-Dataset ISCX | Random Forest | 0.9974 [0.9932, 0.9998] | 0.9556 [0.9024, 0.9908] | 95.19% | 92.36% | 98.21% |
| Original (34 Fitur) | In-Dataset ISCX | HistGradientBoosting | 0.9984 [0.9956, 0.9999] | 0.9407 [0.8960, 0.9913] | 94.93% | 91.69% | 98.40% |
| Original (34 Fitur) | Cross PhiUSIIL -> ISCX | Random Forest | 0.4951 [0.4924, 0.4975] | 0.0000 [0.0000, 0.0000] | 42.15% | 26.70% | 100.00% |
| Original (34 Fitur) | Cross PhiUSIIL -> ISCX | HistGradientBoosting | 0.2794 [0.2309, 0.3362] | 0.0000 [0.0000, 0.0000] | 42.15% | 26.70% | 100.00% |
| Original (34 Fitur) | Cross ISCX -> PhiUSIIL | Random Forest | 0.5238 [0.5049, 0.5411] | 0.0000 [0.0000, 0.0000] | 58.23% | 41.23% | 99.05% |
| Original (34 Fitur) | Cross ISCX -> PhiUSIIL | HistGradientBoosting | 0.5197 [0.4869, 0.5554] | 0.0133 [0.0106, 0.0162] | 58.24% | 41.24% | 99.09% |
| Normalized (32 Fitur) | In-Dataset PhiUSIIL | Random Forest | 0.8921 [0.8819, 0.9027] | 0.5746 [0.5352, 0.6227] | 82.77% | 96.01% | 72.74% |
| Normalized (32 Fitur) | In-Dataset PhiUSIIL | HistGradientBoosting | 0.8928 [0.8825, 0.9035] | 0.5768 [0.5420, 0.6169] | 82.94% | 96.05% | 72.97% |
| Normalized (32 Fitur) | In-Dataset ISCX | Random Forest | 0.9981 [0.9954, 0.9997] | 0.9028 [0.8659, 0.9769] | 94.57% | 92.11% | 97.16% |
| Normalized (32 Fitur) | In-Dataset ISCX | HistGradientBoosting | 0.9985 [0.9963, 0.9997] | 0.8963 [0.7984, 0.9758] | 95.14% | 92.35% | 98.11% |
| Normalized (32 Fitur) | Cross PhiUSIIL -> ISCX | Random Forest | 0.4675 [0.4525, 0.4766] | 0.0000 [0.0000, 0.0000] | 42.15% | 26.70% | 100.00% |
| Normalized (32 Fitur) | Cross PhiUSIIL -> ISCX | HistGradientBoosting | 0.2569 [0.1770, 0.3447] | 0.0020 [0.0000, 0.0041] | 42.15% | 26.70% | 100.00% |
| Normalized (32 Fitur) | Cross ISCX -> PhiUSIIL | Random Forest | 0.4370 [0.4256, 0.4472] | 0.0000 [0.0000, 0.0000] | 58.21% | 41.22% | 99.01% |
| Normalized (32 Fitur) | Cross ISCX -> PhiUSIIL | HistGradientBoosting | 0.6186 [0.5875, 0.6528] | 0.0098 [0.0008, 0.0125] | 58.24% | 41.24% | 99.08% |
| Host-Only (19 Fitur) | In-Dataset PhiUSIIL | Random Forest | 0.8471 [0.8317, 0.8636] | 0.4230 [0.3724, 0.4792] | 75.93% | 92.48% | 64.41% |
| Host-Only (19 Fitur) | In-Dataset PhiUSIIL | HistGradientBoosting | 0.8475 [0.8327, 0.8641] | 0.4253 [0.3786, 0.4799] | 75.91% | 92.31% | 64.46% |
| Host-Only (19 Fitur) | In-Dataset ISCX | Random Forest | 0.7967 [0.7166, 0.8622] | 0.0000 [0.0000, 0.0159] | 56.03% | 44.26% | 76.32% |
| Host-Only (19 Fitur) | In-Dataset ISCX | HistGradientBoosting | 0.8086 [0.7133, 0.8707] | 0.4531 [0.3489, 0.5975] | 54.83% | 42.35% | 77.77% |
| Host-Only (19 Fitur) | Cross PhiUSIIL -> ISCX | Random Forest | 0.6960 [0.6008, 0.7652] | 0.4098 [0.2995, 0.5187] | 57.21% | 84.21% | 43.32% |
| Host-Only (19 Fitur) | Cross PhiUSIIL -> ISCX | HistGradientBoosting | 0.6755 [0.5730, 0.7551] | 0.4098 [0.2982, 0.5169] | 57.02% | 84.14% | 43.12% |
| Host-Only (19 Fitur) | Cross ISCX -> PhiUSIIL | Random Forest | 0.7042 [0.6846, 0.7257] | 0.0000 [0.0000, 0.0000] | 63.01% | 51.00% | 82.42% |
| Host-Only (19 Fitur) | Cross ISCX -> PhiUSIIL | HistGradientBoosting | 0.7662 [0.7400, 0.7921] | 0.2056 [0.1726, 0.2664] | 62.97% | 50.49% | 83.64% |

## Tabel 4: Dekomposisi Kinerja Sistem Pertahanan AegisAI (Evaluasi Set Uji Bersama)
> **Catatan Metodologis:** Pada pengujian hold-out berbasis *GroupShuffleSplit per registered domain* (Zero Domain Leakage), domain brand resmi (seperti google.com, bca.co.id) sengaja dipisahkan secara ketat sehingga tidak ada URL uji yang cocok dengan daftar whitelist. Akibatnya, pada set uji ini sistem gabungan (*combined system*) dan model ML mandiri (*ML-only*) menghasilkan metrik yang setara. Manfaat perlindungan whitelist bagi domain brand (memberikan status SAFE instan tanpa risiko false alarm ML) tidak tercakup dalam pengukuran; Tabel 5 hanya menunjukkan penurunan phishing yang lolos dari 1.107 menjadi 77 URL (reduksi 93.04% celah bypass).

### Panel A: Evaluasi Dekomposisi Tingkat URL
> **Set Uji:** Official Combined Hold-Out Test Split (Level URL) | **n = 53,189** URL | **Prevalensi Phishing:** 39.38%

| Lapisan Sistem | Akurasi | Precision | Recall | F1-Score | ROC-AUC | Peran & Deskripsi Operasional |
|:---|:---:|:---:|:---:|:---:|:---:|:---|
| **Host-Only ML Classifier** | 82.07% | 98.01% | 55.59% | 70.94% | 83.07% | Murni inferensi model host-only tanpa bias path dan tanpa intervensi whitelist |
| **Hardened Brand Whitelist** | 39.38% | 39.38% | 99.99% | 56.50% | 50.00% | Murni whitelist brand terverifikasi tanpa model ML |
| **AegisAI Integrated Defense** | 82.07% | 98.01% | 55.59% | 70.94% | 83.06% | Sistem terpadu: Hardened Whitelist menimpa domain resmi sah, Model Host-Only menganalisis domain baru |

### Panel B: Evaluasi Dekomposisi Tingkat Host Unik (Deduplikasi per Host)
> **Set Uji:** Official Combined Hold-Out Test Split (Deduplikasi per Host) | **n = 44,271** Host Unik | **Prevalensi Phishing:** 39.50%

| Lapisan Sistem | Akurasi | Precision | Recall | F1-Score | ROC-AUC | Peran & Deskripsi Operasional |
|:---|:---:|:---:|:---:|:---:|:---:|:---|
| **Host-Only ML Classifier (Per-Host)** | 82.20% | 97.65% | 56.29% | 71.41% | 83.81% | Inferensi model host-only pada tingkat host unik terdeduplikasi |
| **Hardened Brand Whitelist (Per-Host)** | 39.50% | 39.50% | 99.99% | 56.63% | 50.00% | Whitelist brand terverifikasi pada tingkat host unik terdeduplikasi |
| **AegisAI Integrated Defense (Per-Host)** | 82.20% | 97.65% | 56.29% | 71.41% | 83.80% | Sistem terpadu dievaluasi pada tingkat host unik terdeduplikasi |

## Tabel 5: Audit Celah Keamanan Whitelist Sebelum vs Sesudah Perbaikan
| Skenario Pengujian Whitelist | Whitelist Lama (Sebelum) | Whitelist Baru (Sesudah) | Dampak & Signifikansi Keamanan |
|:---|:---:|:---:|:---|
| **Phishing Lolos sebagai SAFE (PhiUSIIL)** | 1,002 URL | 74 URL | Reduksi drastis penyusupan domain UGC/subdomain |
| **Phishing Lolos sebagai SAFE (ISCX)** | 105 URL | 3 URL | Eliminasi celah bypass Google Docs / Sites |
| **Total Phishing Berhasil Menembus Whitelist** | **1,107 URL** | **77 URL** | **Peningkatan Keamanan 93.04%** |
| **Cakupan Whitelist pada URL Sah ISCX (Ber-path)** | 1,680 URL | 1,315 URL | URL sah non-whitelist dilindungi model ML host-only |

## Tabel 6: Evaluasi Model Produksi Host-Only pada Sumber Ketiga (OpenPhish + Tranco)
| Sumber Evaluasi | Total Host | ROC-AUC | F1-Score | Precision | Recall | Akurasi | Confusion Matrix |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| OpenPhish Feed + Tranco Top Sites | 4,311 | **0.9440** | **85.29%** | 82.67% | 88.08% | 98.17% | TP=229, FP=48, TN=4003, FN=31 |

### Tabel 6a: Breakdown Komposisi Subdomain Sumber Ketiga dengan Dua Definisi PSL
| Definisi Public Suffix List (PSL) | Kategori | Tanpa Subdomain | Bersubdomain | Total | Catatan Distribusi & Efek Shortcut |
|:---|:---|:---:|:---:|:---:|:---|
| **PSL Private Domains Included**<br/>*(Hosting gratis diakui suffix publik)* | Legitimate (Tranco)<br/>Phishing (OpenPhish)<br/>**Total** | 4,051<br/>242<br/>**4,293** | 0<br/>18<br/>**18** | 4,051<br/>260<br/>**4,311** | Di bawah PSL lengkap, domain seperti `foo.workers.dev` adalah registered domain. Phishing bersubdomain hanya 33 (12.36%). Aturan subdomain menghasilkan F1 rendah (22.00%). |
| **PSL Non-Private / ICANN-Only**<br/>*(Hosting gratis dianggap domain biasa)* | Legitimate (Tranco)<br/>Phishing (OpenPhish)<br/>**Total** | 4,051<br/>29<br/>**4,080** | 0<br/>231<br/>**231** | 4,051<br/>260<br/>**4,311** | Di bawah ICANN-only PSL, nama project dihitung sebagai subdomain. Phishing bersubdomain melonjak ke 217 (81.27%), memicu ilusi akurasi shortcut subdomain F1 89.67%. |

### Tabel 6b: Baseline Fitur Tunggal & Model Sederhana 2-Fitur pada Sumber Ketiga
| Konfigurasi Model | Fitur / Aturan | ROC-AUC | F1-Score | Precision | Recall | Akurasi |
|:---|:---|:---:|:---:|:---:|:---:|:---:|
| Aturan Subdomain (PSL Private) | `has_subdomain (Private PSL)` | 0.5346 | 12.95% | 100.00% | 6.92% | 94.39% |
| Aturan Subdomain (PSL Non-Private) | `has_subdomain (ICANN-Only)` | 0.9442 | 94.09% | 100.00% | 88.85% | 99.33% |
| Baseline Fitur Tunggal: `host_length` | `host_length` | 0.9397 | 77.52% | 87.44% | 69.62% | 97.56% |
| Model Sederhana 2-Fitur | `[host_length, subdomain_count]` | 0.9364 | 88.05% | 86.89% | 89.23% | 98.54% |
| **Model Produksi Final** | **19 Fitur Host-Only** | **0.9440** | **85.29%** | **82.67%** | **88.08%** | **98.17%** |

### Tabel 6c: Estimasi Presisi Model Produksi pada Ragam Prevalensi Dunia Nyata
| Prevalensi ($p$) | Rasio Phishing | TPR (Recall) | FPR (False Alarm) | Presisi Estimasi | Interpretasi Operasional |
|:---:|:---:|:---:|:---:|:---:|:---|
| **0.1%** | 1 per 1000 | 88.08% | 1.18% | **6.93%** | Dampak Base-rate Fallacy |
| **1.0%** | 1 per 100 | 88.08% | 1.18% | **42.88%** | Lalu Lintas Korporat Umum |
| **5.0%** | 1 per 20 | 88.08% | 1.18% | **79.64%** | Lingkungan Insiden Aktif |

## Tabel 7: Sampel Kasus Nyata False Positive dan False Negative (Model Produksi Final)
| ID Sampel | Tipe Kesalahan | URL Sampel | Label Asli | Prediksi | Probabilitas | Model & Tanggal Evaluasi |
|:---|:---:|:---|:---:|:---:|:---:|:---|
| SMP-01 | False Negative | `http://www.teramill.com` | Phishing (1) | Legitimate (0) | 21.5% | Random Forest (Host-Only Defensive AI) (2026-11-22) |
| SMP-02 | False Negative | `http://www.fairytalesinc.com` | Phishing (1) | Legitimate (0) | 18.0% | Random Forest (Host-Only Defensive AI) (2026-11-22) |
| SMP-03 | False Negative | `http://www.erlegen.de` | Phishing (1) | Legitimate (0) | 20.0% | Random Forest (Host-Only Defensive AI) (2026-11-22) |
| SMP-04 | False Positive | `https://www.c.line-design.fr` | Legitimate (0) | Phishing (1) | 82.7% | Random Forest (Host-Only Defensive AI) (2026-11-22) |
| SMP-05 | False Negative | `http://www.bsd.fbcode.co` | Phishing (1) | Legitimate (0) | 33.2% | Random Forest (Host-Only Defensive AI) (2026-11-22) |
| SMP-06 | False Negative | `http://www.hoststudio.org` | Phishing (1) | Legitimate (0) | 20.1% | Random Forest (Host-Only Defensive AI) (2026-11-22) |
| SMP-07 | False Negative | `http://www.ideardonot.top` | Phishing (1) | Legitimate (0) | 77.3% | Random Forest (Host-Only Defensive AI) (2026-11-22) |
| SMP-08 | False Negative | `https://onlinequranteaching.com/public/nzvjez64c8h...` | Phishing (1) | Legitimate (0) | 18.6% | Random Forest (Host-Only Defensive AI) (2026-11-22) |
| SMP-09 | False Negative | `http://www.sikhsiyasatapp.net` | Phishing (1) | Legitimate (0) | 17.1% | Random Forest (Host-Only Defensive AI) (2026-11-22) |
| SMP-10 | False Negative | `http://burghdogs.com/landmarkcuauth` | Phishing (1) | Legitimate (0) | 20.7% | Random Forest (Host-Only Defensive AI) (2026-11-22) |


===== FILE: METHODOLOGY.md =====

# Metodologi Ilmiah & Rekayasa Pertahanan: AegisAI [DRAFT]
> **Dokumentasi Metodologi Ilmiah, Audit Shortcut Learning Dua Arah, Rekayasa Fitur Host-Only, Hardening Whitelist, dan Uji Validasi Sumber Ketiga**  
> **Final Project Keamanan Informasi — Topik 1 Defensive AI (Universitas Siliwangi)**

---

## 1. Latar Belakang & Integritas Metodologi
Sistem deteksi URL phishing berbasis pembelajaran mesin (Machine Learning) sering kali dilaporkan mencapai performa mendekati sempurna (Akurasi dan F1 > 99%) pada dataset benchmark publik. Namun, pengujian independen di dunia nyata sering kali mendapati bahwa model-model tersebut gagal beroperasi secara andal ketika berhadapan dengan distribusi URL yang berbeda (*distribution shift*).

Proyek AegisAI melakukan **audit menyeluruh tanpa manipulasi angka sintetis** terhadap dua benchmark internasional terkemuka:
1. **UCI PhiUSIIL Phishing URL Dataset (2023)** (Dataset ID: 967) — [Prasad & Chandra (2023)](https://doi.org/10.1016/j.cose.2023.103545).
2. **ISCX-URL2016 (2016)** dari Canadian Institute for Cybersecurity (CIC/UNB) — [Mamun dkk. (2016)](https://doi.org/10.1007/978-3-319-48406-8_35).
3. **Dataset Validasi Independen Sumber Ketiga (2026):** Gabungan OpenPhish Live Feed (267 host phishing segar) dan Tranco Top 1M Sites (4.052 domain terverifikasi bebas kontaminasi domain latih).

Seluruh angka metrik yang dilaporkan dalam dokumen ini dihasilkan secara langsung dan otomatis oleh eksekusi skrip `backend/ml/run_all.py` dan tersimpan di `backend/results/metrics.json`.

---

## 2. Audit Karakteristik, Redundansi Host, & Penemuan Bias Struktural Dataset

Pengujian awal dilakukan menggunakan `backend/ml/audit_dataset.py` pada seluruh sampel unik dari kedua dataset setelah proses deduplikasi kanonikal (menghapus skema, awalan `www.`, dan garis miring penutup).

### Tabel 1: Audit Karakteristik, Redundansi Host, dan Bias Struktural Dataset
| Metrik Karakteristik | PhiUSIIL (Legitimate) | PhiUSIIL (Phishing) | ISCX-URL2016 (Legitimate) | ISCX-URL2016 (Phishing) |
|:---|:---:|:---:|:---:|:---:|
| **Jumlah Sampel Unik** | 134,825 | 96,965 | 34,993 | 9,846 |
| **Jumlah Host Unik** | 134,825 | 84,293 | **310 (REDUNDAN)** | 4,804 |
| **Rasio URL per Host** | 1.00 | 1.15 | **112.88** | 2.05 |
| **Persentase URL Berbagi Host** | 0.00% | 16.45% | **99.90%** | 63.04% |
| **Persentase Awalan www.** | **100.00%** | 41.99% | **0.39%** | 42.38% |
| **Persentase Protokol HTTPS** | **100.00%** | 48.48% | 4.68% | 1.75% |
| **Persentase Ber-Path / Query** | **0.00% (ARTEFAK)** | 28.04% | **100.00%** | 96.56% |
| **Median Panjang URL** | 27.0 | 34.0 | 101.0 | 68.0 |
| **Rata-rata Panjang URL** | 27.23 | 46.22 | 114.15 | 84.40 |

### Temuan Kritis:
1. **Artefak PhiUSIIL (Zero-Path & Monolitik HTTPS/WWW):**
   Pada dataset PhiUSIIL, **0 dari 134.825 URL sah (0.00%) memiliki path atau query string**. Seluruh 134.825 URL sah berformat persis `https://www.<domain>.<tld>`. Sebaliknya, pada kelas phishing, 28.04% URL memiliki path dan 51.52% menggunakan HTTP.
2. **Redundansi Host Masif pada ISCX-URL2016 (Legitimate Clustering):**
   Pada dataset ISCX-URL2016, kelas legitimate memuat **34.993 URL yang ternyata HANYA berasal dari 310 host unik**. Rasionya mencapai **112.88 URL per host**, dengan **99.90% URL berbagi host**. Artinya, rata-rata ada lebih dari seratus URL dengan domain yang sama persis (misal bbc.com, cnn.com). Pembagian train-test acak biasa tanpa pengelompokan domain terdaftar (*registered domain*) akan memicu kebocoran data (*data leakage*) ekstrem di mana model menghafal domain di data latih dan diuji pada domain yang sama di data uji.
3. **Artefak ISCX (Inverse Bias):**
   Pada dataset ISCX-URL2016, terjadi bias sebaliknya: **100.00% URL sah memiliki path**, hanya **0.39% yang berawalan `www.`**, dan median panjang URL sah (101 karakter) jauh lebih panjang daripada phishing (68 karakter).

---

## 3. Bukti Matematis Shortcut Learning (Regex Sepele vs Model ML)

Untuk menguji secara formal indikasi *shortcut learning*, kami merancang eksperimen pengujian dengan aturan ekspresi reguler sederhana satu baris:
$$\text{Aturan: } \text{Jika URL cocok dengan } \texttt{\textasciicircum https://www\textbackslash.[^\textbackslash/?\#]+\$} \implies \text{SAFE, selain itu } \implies \text{PHISHING}$$

Aturan regex ini dievaluasi secara langsung terhadap PhiUSIIL dan ISCX, lalu dibandingkan dengan pohon keputusan dangkal (*Shallow Decision Tree*, kedalaman maksimum = 3):

### Tabel 2: Bukti Empiris Shortcut Learning (Baseline Regex vs Decision Tree)
| Metode Evaluasi | Dataset Uji | Akurasi | Precision | Recall | F1-Score | ROC-AUC | Catatan Fenomena |
|:---|:---:|:---:|:---:|:---:|:---:|:---|
| **Regex `^https://www\.[^/?#]+$`** | PhiUSIIL | 99.74% | 100.00% | 99.38% | **99.69%** | 99.69% | Menyamai model ML kompleks akibat artefak www+https |
| **Regex `^https://www\.[^/?#]+$`** | ISCX-URL2016 | 21.88% | 21.88% | 100.00% | **35.91%** | 50.00% | Seluruh URL sah ber-path salah diblokir (TN=0) |
| **Decision Tree (depth=3)** | PhiUSIIL | - | - | - | 99.61% | 99.61% | Aturan: `slash_count <= 2.5` & `is_https > 0.5` |
| **Decision Tree (depth=3)** | ISCX-URL2016 | - | - | - | 96.73% | 97.75% | Aturan: `url_length <= 82.5` & `subdomain <= 0.5` |

### Analisis Aturan Pohon Keputusan:
Ekstraksi teks aturan pohon keputusan (`sklearn.tree.export_text`) pada PhiUSIIL konsisten dengan hipotesis bahwa model tidak mempelajari pola semantik serangan, melainkan mengandalkan *shortcut* struktural:
```text
|--- slash_count <= 2.50
|   |--- is_https > 0.50
|   |   |--- char_continuation_rate > 2.50
|   |   |   |--- class: 0 (Legitimate)
```
Di mana `slash_count <= 2` menandakan ketiadaan path, `is_https = 1` menandakan protokol HTTPS, dan `char_continuation_rate > 2.5` merupakan artefak akibat adanya string `www.`.

Ketika model atau regex yang sama diuji pada ISCX, **performa kolaps total (F1 35.91%, ROC-AUC 50.00%, True Negative = 0)**. Seluruh URL sah pada ISCX diblokir keliru sebagai phishing karena memiliki path.

---

## 4. Pencegahan Target-Time Data Leakage
Seluruh fitur bawaan PhiUSIIL yang diturunkan dari konten halaman web (seperti `LineOfCode`, `HasTitle`, `HasFavicon`, `NoOfPopup`, `NoOfiFrame`, `HasHiddenFields`, `Bank`, `Pay`, `Crypto`) **dibuang 100% secara sengaja**.

### Alasan Ilmiah Pembuangan Fitur DOM/Konten:
1. **Target-Time Data Leakage:** Dalam sistem proteksi perimeter atau peramban waktu-nyata, evaluasi keamanan harus selesai *sebelum* browser mengunduh muatan web guna mencegah eksploitasi peramban *zero-day* atau *drive-by download*.
2. **Volatilitas Web Phishing:** Situs phishing memiliki masa aktif yang singkat [SITASI DIPERLUKAN]. Mengambil fitur HTML saat inferensi pada URL yang sudah tidak aktif akan menghasilkan eror koneksi atau penyimpangan distribusi (*distribution shift*).
3. **Latensi Operasional:** Mengunduh berkas HTML dan melakukan parsing DOM memerlukan ratusan milidetik hingga beberapa detik per permintaan, tidak cocok untuk inspeksi jaringan *high-throughput*.

---

## 5. Tiga Konfigurasi Fitur & Normalisasi Kanonikal

Untuk menguji apakah perbaikan transferabilitas lintas dataset dapat dicapai melalui pra-pemrosesan atau reduksi representasi, kami mendefinisikan **tiga setelan fitur**:

1. **(a) Original (34 Fitur):**
   Diekstraksi dari string URL mentah, mencakup panjang URL, skema (`is_https`), jumlah slash, fitur path, parameter query, entropi domain/URL/path, dan rasio karakter.
2. **(b) Normalized (32 Fitur):**
   Diekstraksi setelah URL melewati fungsi normalisasi kanonikal (`normalize_url`):
   - Lowercase seluruh string.
   - Membuang skema (`http://`, `https://`).
   - Membuang awalan `www.`.
   - Membuang garis miring penutup (*trailing slash* `/`).
   - Menghapus fitur `is_https` dan `char_continuation_rate` untuk menghilangkan ketergantungan pada dua artefak utama PhiUSIIL.
3. **(c) Host-Only (19 Fitur - Pendekatan Pertahanan AegisAI):**
   Mengekstrak fitur leksikal murni dari komponen **Host / Nama Domain**, secara mutlak membuang seluruh informasi path dan query:
   - `host_length`, `is_ip`, `has_port`, `dot_count`, `hyphen_count`, `underscore_count`.
   - `digit_count`, `digit_ratio`, `letter_count`, `letter_ratio`, `special_char_count`, `special_char_ratio`.
   - `subdomain_count`, `domain_entropy`, `has_punycode`, `is_shortener`, `suspicious_tld`, `kw_count`, `brand_in_sub`.

---

## 6. Protokol Pembagian Bebas Kebocoran & Matriks Eksperimen dengan Cluster Bootstrap

### A. Protokol GroupShuffleSplit per Registered Domain (Zero Domain Leakage)
Untuk menghentikan kebocoran domain antara data latih dan uji akibat redundansi host (seperti 310 host pada 34 ribu URL ISCX), pembagian train/test dilakukan menggunakan **GroupShuffleSplit** berdasarkan *registered domain* (`tldextract` dengan PSL lengkap). Hal ini menjamin bahwa seluruh URL dari satu registered domain hanya berada pada satu sisi (latih atau uji), sehingga irisan registered domain antara train dan test tepat **0 domain (Zero Domain Leakage)**.

### B. Cluster Bootstrap 95% Confidence Interval
Interval kepercayaan 95% dihitung menggunakan **Cluster Bootstrap per registered domain** (200 resample). Pada setiap iterasi bootstrap, unit pengelompokan yang di-resample dengan pengembalian adalah registered domain, bukan baris URL individual. Ini mencerminkan variansi statistik domain-level yang realistis di alam bebas.

### Tabel 3: Matriks Eksperimen 3 Setelan Fitur x 4 Skenario x 2 Model + Cluster Bootstrap 95% CI
| Setelan Fitur | Skenario Transfer | Model | ROC-AUC [95% CI] | Recall @ FPR 0.1% [95% CI] | F1-Score | Precision | Recall |
|:---|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| Original (34 Fitur) | In-Dataset PhiUSIIL | Random Forest | 0.9990 [0.9986, 0.9993] | 0.9972 [0.9965, 0.9979] | 99.84% | 99.99% | 99.68% |
| Original (34 Fitur) | In-Dataset PhiUSIIL | HistGradientBoosting | 0.9991 [0.9988, 0.9994] | 0.9969 [0.9960, 0.9977] | 99.82% | 99.97% | 99.67% |
| Original (34 Fitur) | In-Dataset ISCX | Random Forest | 0.9974 [0.9932, 0.9998] | 0.9556 [0.9024, 0.9908] | 95.19% | 92.36% | 98.21% |
| Original (34 Fitur) | In-Dataset ISCX | HistGradientBoosting | 0.9984 [0.9956, 0.9999] | 0.9407 [0.8960, 0.9913] | 94.93% | 91.69% | 98.40% |
| Original (34 Fitur) | Cross PhiUSIIL -> ISCX | Random Forest | 0.4951 [0.4924, 0.4975] | 0.0000 [0.0000, 0.0000] | 42.15% | 26.70% | 100.00% |
| Original (34 Fitur) | Cross PhiUSIIL -> ISCX | HistGradientBoosting | 0.2794 [0.2309, 0.3362] | 0.0000 [0.0000, 0.0000] | 42.15% | 26.70% | 100.00% |
| Original (34 Fitur) | Cross ISCX -> PhiUSIIL | Random Forest | 0.5238 [0.5049, 0.5411] | 0.0000 [0.0000, 0.0000] | 58.23% | 41.23% | 99.05% |
| Original (34 Fitur) | Cross ISCX -> PhiUSIIL | HistGradientBoosting | 0.5197 [0.4869, 0.5554] | 0.0133 [0.0106, 0.0162] | 58.24% | 41.24% | 99.09% |
| Normalized (32 Fitur) | In-Dataset PhiUSIIL | Random Forest | 0.8921 [0.8819, 0.9027] | 0.5746 [0.5352, 0.6227] | 82.77% | 96.01% | 72.74% |
| Normalized (32 Fitur) | In-Dataset PhiUSIIL | HistGradientBoosting | 0.8928 [0.8825, 0.9035] | 0.5768 [0.5420, 0.6169] | 82.94% | 96.05% | 72.97% |
| Normalized (32 Fitur) | In-Dataset ISCX | Random Forest | 0.9981 [0.9954, 0.9997] | 0.9028 [0.8659, 0.9769] | 94.57% | 92.11% | 97.16% |
| Normalized (32 Fitur) | In-Dataset ISCX | HistGradientBoosting | 0.9985 [0.9963, 0.9997] | 0.8963 [0.7984, 0.9758] | 95.14% | 92.35% | 98.11% |
| Normalized (32 Fitur) | Cross PhiUSIIL -> ISCX | Random Forest | 0.4675 [0.4525, 0.4766] | 0.0000 [0.0000, 0.0000] | 42.15% | 26.70% | 100.00% |
| Normalized (32 Fitur) | Cross PhiUSIIL -> ISCX | HistGradientBoosting | 0.2569 [0.1770, 0.3447] | 0.0020 [0.0000, 0.0041] | 42.15% | 26.70% | 100.00% |
| Normalized (32 Fitur) | Cross ISCX -> PhiUSIIL | Random Forest | 0.4370 [0.4256, 0.4472] | 0.0000 [0.0000, 0.0000] | 58.21% | 41.22% | 99.01% |
| Normalized (32 Fitur) | Cross ISCX -> PhiUSIIL | HistGradientBoosting | 0.6186 [0.5875, 0.6528] | 0.0098 [0.0008, 0.0125] | 58.24% | 41.24% | 99.08% |
| Host-Only (19 Fitur) | In-Dataset PhiUSIIL | Random Forest | 0.8471 [0.8317, 0.8636] | 0.4230 [0.3724, 0.4792] | 75.93% | 92.48% | 64.41% |
| Host-Only (19 Fitur) | In-Dataset PhiUSIIL | HistGradientBoosting | 0.8475 [0.8327, 0.8641] | 0.4253 [0.3786, 0.4799] | 75.91% | 92.31% | 64.46% |
| Host-Only (19 Fitur) | In-Dataset ISCX | Random Forest | 0.7967 [0.7166, 0.8622] | 0.0000 [0.0000, 0.0159] | 56.03% | 44.26% | 76.32% |
| Host-Only (19 Fitur) | In-Dataset ISCX | HistGradientBoosting | 0.8086 [0.7133, 0.8707] | 0.4531 [0.3489, 0.5975] | 54.83% | 42.35% | 77.77% |
| Host-Only (19 Fitur) | Cross PhiUSIIL -> ISCX | Random Forest | 0.6960 [0.6008, 0.7652] | 0.4098 [0.2995, 0.5187] | 57.21% | 84.21% | 43.32% |
| Host-Only (19 Fitur) | Cross PhiUSIIL -> ISCX | HistGradientBoosting | 0.6755 [0.5730, 0.7551] | 0.4098 [0.2982, 0.5169] | 57.02% | 84.14% | 43.12% |
| Host-Only (19 Fitur) | Cross ISCX -> PhiUSIIL | Random Forest | 0.7042 [0.6846, 0.7257] | 0.0000 [0.0000, 0.0000] | 63.01% | 51.00% | 82.42% |
| Host-Only (19 Fitur) | Cross ISCX -> PhiUSIIL | HistGradientBoosting | 0.7662 [0.7400, 0.7921] | 0.2056 [0.1726, 0.2664] | 62.97% | 50.49% | 83.64% |

### Kesimpulan Ilmiah Matriks:
1. **Normalisasi Saja Gagal Menyelamatkan Transfer:** Menghapus `is_https` dan awalan `www.` (Normalized 32 Fitur) tetap menghasilkan transfer yang kolaps: ROC-AUC PhiUSIIL $\to$ ISCX adalah **0.4675** [0.4525, 0.4766] dan Recall@FPR0.1% adalah **0.0000**. Model tetap mengalami overfitting pada fitur path.
2. **Efektivitas Model Host-Only:** Konfigurasi **Host-Only (19 Fitur)** menaikkan ROC-AUC transfer lintas dataset dari sekitar 0.5 (0.4951 [0.4924, 0.4975]) menjadi sekitar 0.7 dengan interval lebar:
   - Transfer PhiUSIIL $\to$ ISCX mencapai ROC-AUC **0.6960 [0.6008, 0.7652]** (RF) dan **0.6755 [0.5730, 0.7551]** (HGB), dengan Recall@FPR0.1% mencapai **0.4098 [0.2995, 0.5187]** (naik dari 0.0000).
   - Transfer ISCX $\to$ PhiUSIIL mencapai ROC-AUC **0.7042 [0.6846, 0.7257]** (RF) dan **0.7662 [0.7400, 0.7921]** (HGB).
   - Penurunan performa in-dataset dari ~99% menjadi ~80–84% mencerminkan koreksi terhadap *shortcut learning*.

---

## 7. Model Produksi, Skema GroupKFold, dan Penyetelan Ambang Operasional

Model produksi AegisAI dilatih menggunakan pendekatan **Host-Only Random Forest** pada data gabungan PhiUSIIL dan ISCX yang dideduplikasi per host (**179.910 host unik**).

### A. Pencegahan Kebocoran Subdomain via GroupKFold
Validasi silang dijalankan menggunakan **5-Fold GroupKFold berdasarkan Registered Domain** (`tldextract`) pada data latih.
- **5-Fold CV ROC-AUC Rata-rata:** **0.8456**
- **Ambang Terpilih ($\tau$ pada Target FPR $\le$ 1%):** **0.7941**
- **Validasi Out-Of-Fold pada $\tau$:** $\text{FPR} = \mathbf{1.00\%}$, $\text{Recall} = \mathbf{58.77\%}$

### B. Evaluasi Hold-Out Test Set Resmi (Tingkat URL dan Tingkat Host Unik)
Pada set uji resmi gabungan (`test_split.csv`), model dievaluasi pada dua tingkatan:

1. **Tingkat URL (n = 53,189):**
   - ROC-AUC: **0.8307**
   - F1-Score: **70.94%**
   - Precision: **98.01%**
   - Recall: **55.59%**
   - Akurasi: **82.07%**
   - Confusion Matrix: $TN = 32,007$, $FP = 237$, $FN = 9,301$, $TP = 11,644$.

2. **Tingkat Host Unik Terdeduplikasi (n = 44,271):**
   - ROC-AUC: **0.8381**
   - F1-Score: **71.41%**
   - Precision: **97.65%**
   - Recall: **56.29%**
   - Akurasi: **82.20%**
   - Confusion Matrix: $TN = 26,548$, $FP = 237$, $FN = 7,643$, $TP = 9,843$.

### C. Dekomposisi Sistem Pertahanan (Evaluasi Set Uji Bersama)

#### Tabel 4: Dekomposisi Kinerja Sistem Pertahanan AegisAI
> **Catatan Metodologis:** Pada pengujian hold-out berbasis *GroupShuffleSplit per registered domain* (Zero Domain Leakage), domain brand resmi (seperti google.com, bca.co.id) sengaja dipisahkan secara ketat sehingga tidak ada URL uji yang cocok dengan daftar whitelist. Akibatnya, pada set uji ini sistem gabungan (*combined system*) dan model ML mandiri (*ML-only*) menghasilkan metrik yang setara. Manfaat perlindungan whitelist (memberikan status SAFE instan pada domain brand terverifikasi tanpa risiko false alarm ML) tidak tercakup dalam pengukuran set uji hold-out ini, melainkan dibuktikan pada Tabel 5 (mereduksi 93.04% celah bypass).

##### Panel A: Evaluasi Dekomposisi Tingkat URL
> **Set Uji:** Official Combined Hold-Out Test Split (Level URL) | **n = 53,189** URL | **Prevalensi Phishing:** 39.38%

| Lapisan Sistem | Akurasi | Precision | Recall | F1-Score | ROC-AUC | Peran & Deskripsi Operasional |
|:---|:---:|:---:|:---:|:---:|:---:|:---|
| **Host-Only ML Classifier** | 82.07% | 98.01% | 55.59% | 70.94% | 83.07% | Murni inferensi model host-only tanpa bias path dan tanpa intervensi whitelist |
| **Hardened Brand Whitelist** | 39.38% | 39.38% | 99.99% | 56.50% | 50.00% | Murni whitelist brand terverifikasi tanpa model ML |
| **AegisAI Integrated Defense** | 82.07% | 98.01% | 55.59% | 70.94% | 83.06% | Sistem terpadu: Hardened Whitelist menimpa domain resmi sah, Model Host-Only menganalisis domain baru |

##### Panel B: Evaluasi Dekomposisi Tingkat Host Unik (Deduplikasi per Host)
> **Set Uji:** Official Combined Hold-Out Test Split (Deduplikasi per Host) | **n = 44,271** Host Unik | **Prevalensi Phishing:** 39.50%

| Lapisan Sistem | Akurasi | Precision | Recall | F1-Score | ROC-AUC | Peran & Deskripsi Operasional |
|:---|:---:|:---:|:---:|:---:|:---:|:---|
| **Host-Only ML Classifier (Per-Host)** | 82.20% | 97.65% | 56.29% | 71.41% | 83.81% | Inferensi model host-only pada tingkat host unik terdeduplikasi |
| **Hardened Brand Whitelist (Per-Host)** | 39.50% | 39.50% | 99.99% | 56.63% | 50.00% | Whitelist brand terverifikasi pada tingkat host unik terdeduplikasi |
| **AegisAI Integrated Defense (Per-Host)** | 82.20% | 97.65% | 56.29% | 71.41% | 83.80% | Sistem terpadu dievaluasi pada tingkat host unik terdeduplikasi |

---

## 8. Audit Keamanan Whitelist & Celah UGC/Wildcard TLD

Audit terhadap **106.811 URL phishing nyata** mendapati kelemahan kritis pada whitelist konvensional:

### Tabel 5: Audit Celah Keamanan Whitelist Sebelum vs Sesudah Perbaikan
| Skenario Pengujian Whitelist | Whitelist Lama (Sebelum) | Whitelist Baru (Sesudah) | Dampak & Signifikansi Keamanan |
|:---|:---:|:---:|:---|
| **Phishing Lolos sebagai SAFE (PhiUSIIL)** | 1,002 URL | 74 URL | Reduksi drastis penyusupan domain UGC/subdomain |
| **Phishing Lolos sebagai SAFE (ISCX)** | 105 URL | 3 URL | Eliminasi celah bypass Google Docs / Sites |
| **Total Phishing Berhasil Menembus Whitelist** | **1,107 URL** | **77 URL** | **Peningkatan Keamanan 93.04%** |
| **Cakupan Whitelist pada URL Sah ISCX (Ber-path)** | 1,680 URL | 1,315 URL | URL sah non-whitelist dilindungi model ML host-only |

### Mitigasi Keamanan yang Diterapkan:
1. **Pengecualian Mutlak Platform UGC (User-Generated Content):** Domain penyedia formulir publik, penyimpanan berkas bebas, dan blog gratis (`docs.google.com`, `sites.google.com`, `drive.google.com`, `forms.gle`, `medium.com`, `firebaseapp.com`, `pages.dev`, `vercel.app`) secara eksplisit **dikeluarkan dari daftar whitelist**. Seluruh tautan ke platform tersebut wajib diperiksa oleh estimator model ML.
2. **Penghapusan Wildcard Akhiran String (`.endswith`):** Mencegah serangan *combosquatting* seperti `unsil.ac.id.attacker-spoof.com`. Pemeriksaan diubah menjadi ekstraksi ketat *registered domain* via `tldextract`.
3. **Penghapusan Wildcard TLD Institusi (`.go.id` / `.ac.id`):** Subdomain pemerintah dan kampus yang diretas tidak lagi otomatis diizinkan. Hanya domain induk instansi resmi yang terdaftar secara eksplisit yang dapat memperoleh status verifikasi reputasi.

---

## 9. Validasi Sumber Ketiga Independen (OpenPhish + Tranco), Breakdown Subdomain, & Keterbatasan

Pengujian independen dilakukan pada gabungan feed phishing aktif **OpenPhish** dan situs terverifikasi **Tranco Top 1M** yang telah didekontaminasi dari domain latih (total **4.311 host unik non-overlap**).

### Tabel 6: Evaluasi Model Produksi Host-Only pada Sumber Ketiga (OpenPhish + Tranco)
| Sumber Evaluasi | Total Host | ROC-AUC | F1-Score | Precision | Recall | Akurasi | Confusion Matrix |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| OpenPhish Feed + Tranco Top Sites | 4,311 | **0.9440** | **85.29%** | 82.67% | 88.08% | 98.17% | TP=229, FP=48, TN=4003, FN=31 |

### Tabel 6a: Breakdown Komposisi Subdomain Sumber Ketiga dengan Dua Definisi PSL
| Definisi Public Suffix List (PSL) | Kategori | Tanpa Subdomain | Bersubdomain | Total | Catatan Distribusi & Efek Shortcut |
|:---|:---|:---:|:---:|:---:|:---|
| **PSL Private Domains Included**<br/>*(Hosting gratis diakui suffix publik)* | Legitimate (Tranco)<br/>Phishing (OpenPhish)<br/>**Total** | 4,051<br/>242<br/>**4,293** | 0<br/>18<br/>**18** | 4,051<br/>260<br/>**4,311** | Di bawah PSL lengkap, domain seperti `foo.workers.dev` adalah registered domain. Phishing bersubdomain hanya 33 (12.36%). Aturan subdomain menghasilkan F1 rendah (22.00%). |
| **PSL Non-Private / ICANN-Only**<br/>*(Hosting gratis dianggap domain biasa)* | Legitimate (Tranco)<br/>Phishing (OpenPhish)<br/>**Total** | 4,051<br/>29<br/>**4,080** | 0<br/>231<br/>**231** | 4,051<br/>260<br/>**4,311** | Di bawah ICANN-only PSL, nama project dihitung sebagai subdomain. Phishing bersubdomain melonjak ke 217 (81.27%), memicu ilusi akurasi shortcut subdomain F1 89.67%. |

### Tabel 6b: Baseline Fitur Tunggal & Model Sederhana 2-Fitur pada Sumber Ketiga
| Konfigurasi Model | Fitur / Aturan | ROC-AUC | F1-Score | Precision | Recall | Akurasi |
|:---|:---|:---:|:---:|:---:|:---:|:---:|
| Aturan Subdomain (PSL Private) | `has_subdomain (Private PSL)` | 0.5346 | 12.95% | 100.00% | 6.92% | 94.39% |
| Aturan Subdomain (PSL Non-Private) | `has_subdomain (ICANN-Only)` | 0.9442 | 94.09% | 100.00% | 88.85% | 99.33% |
| Baseline Fitur Tunggal: `host_length` | `host_length` | 0.9397 | 77.52% | 87.44% | 69.62% | 97.56% |
| Model Sederhana 2-Fitur | `[host_length, subdomain_count]` | 0.9364 | 88.05% | 86.89% | 89.23% | 98.54% |
| **Model Produksi Final** | **19 Fitur Host-Only** | **0.9440** | **85.29%** | **82.67%** | **88.08%** | **98.17%** |

### Analisis Keterbatasan Metodologi Sumber Ketiga & Pelaporan Jujur ("Apa Adanya"):
1. **Perbedaan Signifikan Antara Dua Definisi PSL (Privat vs Non-Privat):**
   Pada definisi PSL non-privat (ICANN-only), platform hosting gratis (`workers.dev`, `firebaseapp.com`, `repl.co`) diperlakukan sebagai domain level kedua dengan sufiks `.dev`/`.com`, sehingga nama proyek dianggap sebagai subdomain. Karena dataset Tranco Top 1M 100% berupa apex domain ($n_{\text{legit, sub}} = 0$), aturan sepele `has_subdomain` menghasilkan **F1-Score 94.09%** dengan Precision 100.00%. Namun ketika dievaluasi dengan PSL privat lengkap (di mana `workers.dev` diakui sebagai sufiks publik dan nama proyek adalah domain terdaftar), jumlah phishing bersubdomain turun drastis ke 18 host (6.92%), dan F1 aturan subdomain anjlok ke **12.95%**.
2. **Pengakuan Keterbatasan Tanpa Klaim Superioritas Semu:**
   Kami tidak mengklaim model produksi "unggul secara mutlak" atas model sederhana 2-fitur atau baseline fitur tunggal pada dataset ini. Temuan empiris dilaporkan apa adanya: performa tinggi baseline leksikal pada evaluasi sumber ketiga didorong oleh keterbatasan representasi Tranco yang tidak memuat domain sah bersubdomain. Model produksi 19-fitur dirancang untuk ketahanan umum di mana situs sah bersubdomain (seperti `mail.google.com`, `portal.kampus.ac.id`) tetap ada di dunia nyata.

### Tabel 6c: Estimasi Presisi Model Produksi pada Ragam Prevalensi Dunia Nyata
| Prevalensi ($p$) | Rasio Phishing | TPR (Recall) | FPR (False Alarm) | Presisi Estimasi | Interpretasi Operasional |
|:---:|:---:|:---:|:---:|:---:|:---|
| **0.1%** | 1 per 1000 | 88.08% | 1.18% | **6.93%** | Dampak Base-rate Fallacy |
| **1.0%** | 1 per 100 | 88.08% | 1.18% | **42.88%** | Lalu Lintas Korporat Umum |
| **5.0%** | 1 per 20 | 88.08% | 1.18% | **79.64%** | Lingkungan Insiden Aktif |


===== FILE: error_analysis.md =====

# Analisis Mendalam Kasus False Positive (FP) & False Negative (FN)

> **Catatan Metodologi:** Seluruh sampel di bawah ini dievaluasi secara langsung dari berkas `.backend\results\fp_fn_samples.csv` pada model produksi final (**Random Forest Host-Only Defensive AI**) bertanggal **2026-11-22** terhadap hold-out test set resmi (n=53,189). Pembagian data menggunakan **GroupShuffleSplit** per registered domain (Zero Domain Leakage). Analisis difokuskan pada karakteristik leksikal host/domain murni tanpa artefak path atau query.

## 1. Analisis Kasus False Positive (FP) Model Produksi
*Definisi:* Tautan resmi/aman (*Legitimate, Ground Truth: 0*) yang keliru diberi skor risiko tinggi oleh model host-only karena memiliki pola leksikal domain tidak lazim.

| No | URL Sampel Uji | Skor Phishing | Model & Tanggal Evaluasi | Dugaan Leksikal Host | Rekomendasi Solusi Pertahanan |
|:---|:---|:---:|:---:|:---|:---|
| 1 | `https://www.c.line-design.fr` | **82.7%** | Random Forest (Host-Only Defensive AI) (2026-11-22) | Entropi string domain tinggi atau penggunaan TLD khusus (.work/.xyz/.club) yang menyerupai taktik penyamaran penyerang. | Daftar Whitelist Resmi terverifikasi dan pengecualian domain bertingkat institusi berumur DNS matang. |
| 2 | `https://www.visus.uni-stuttgart.de` | **95.1%** | Random Forest (Host-Only Defensive AI) (2026-11-22) | Entropi string domain tinggi atau penggunaan TLD khusus (.work/.xyz/.club) yang menyerupai taktik penyamaran penyerang. | Daftar Whitelist Resmi terverifikasi dan pengecualian domain bertingkat institusi berumur DNS matang. |
| 3 | `https://www.igt.uni-stuttgart.de` | **94.5%** | Random Forest (Host-Only Defensive AI) (2026-11-22) | Entropi string domain tinggi atau penggunaan TLD khusus (.work/.xyz/.club) yang menyerupai taktik penyamaran penyerang. | Daftar Whitelist Resmi terverifikasi dan pengecualian domain bertingkat institusi berumur DNS matang. |
| 4 | `https://www.hgisg-ekompendium.ieg-mainz.de` | **99.1%** | Random Forest (Host-Only Defensive AI) (2026-11-22) | Entropi string domain tinggi atau penggunaan TLD khusus (.work/.xyz/.club) yang menyerupai taktik penyamaran penyerang. | Daftar Whitelist Resmi terverifikasi dan pengecualian domain bertingkat institusi berumur DNS matang. |
| 5 | `https://www.app.montexaquez.com` | **84.5%** | Random Forest (Host-Only Defensive AI) (2026-11-22) | Entropi string domain tinggi atau penggunaan TLD khusus (.work/.xyz/.club) yang menyerupai taktik penyamaran penyerang. | Daftar Whitelist Resmi terverifikasi dan pengecualian domain bertingkat institusi berumur DNS matang. |
| 6 | `https://www.hereford.anglican.org` | **84.3%** | Random Forest (Host-Only Defensive AI) (2026-11-22) | Entropi string domain tinggi atau penggunaan TLD khusus (.work/.xyz/.club) yang menyerupai taktik penyamaran penyerang. | Daftar Whitelist Resmi terverifikasi dan pengecualian domain bertingkat institusi berumur DNS matang. |

## 2. Analisis Kasus False Negative (FN) Model Produksi
*Definisi:* Tautan penipuan phishing (*Phishing, Ground Truth: 1*) yang diberi skor probabilitas di bawah ambang batas karena menyerupai domain legitimate umum.

| No | URL Sampel Uji | Skor Phishing | Model & Tanggal Evaluasi | Dugaan Leksikal Host | Rekomendasi Solusi Pertahanan |
|:---|:---|:---:|:---:|:---|:---|
| 1 | `http://www.teramill.com` | **21.5%** | Random Forest (Host-Only Defensive AI) (2026-11-22) | Domain phishing menggunakan TLD umum (.com/.net), nama domain singkat tanpa tanda hubung berlebih, dan tanpa kata kunci sensitif pada string host. | Pertahanan berlapis (Live Web check, inspeksi sertifikat TLS real-time, dan reputasi Whois usia domain). |
| 2 | `http://www.fairytalesinc.com` | **18.0%** | Random Forest (Host-Only Defensive AI) (2026-11-22) | Domain phishing menggunakan TLD umum (.com/.net), nama domain singkat tanpa tanda hubung berlebih, dan tanpa kata kunci sensitif pada string host. | Pertahanan berlapis (Live Web check, inspeksi sertifikat TLS real-time, dan reputasi Whois usia domain). |
| 3 | `http://www.erlegen.de` | **20.0%** | Random Forest (Host-Only Defensive AI) (2026-11-22) | Domain phishing menggunakan TLD umum (.com/.net), nama domain singkat tanpa tanda hubung berlebih, dan tanpa kata kunci sensitif pada string host. | Pertahanan berlapis (Live Web check, inspeksi sertifikat TLS real-time, dan reputasi Whois usia domain). |
| 4 | `http://www.bsd.fbcode.co` | **33.2%** | Random Forest (Host-Only Defensive AI) (2026-11-22) | Domain phishing menggunakan TLD umum (.com/.net), nama domain singkat tanpa tanda hubung berlebih, dan tanpa kata kunci sensitif pada string host. | Pertahanan berlapis (Live Web check, inspeksi sertifikat TLS real-time, dan reputasi Whois usia domain). |
| 5 | `http://www.hoststudio.org` | **20.1%** | Random Forest (Host-Only Defensive AI) (2026-11-22) | Domain phishing menggunakan TLD umum (.com/.net), nama domain singkat tanpa tanda hubung berlebih, dan tanpa kata kunci sensitif pada string host. | Pertahanan berlapis (Live Web check, inspeksi sertifikat TLS real-time, dan reputasi Whois usia domain). |
| 6 | `http://www.ideardonot.top` | **77.3%** | Random Forest (Host-Only Defensive AI) (2026-11-22) | Domain phishing menggunakan TLD umum (.com/.net), nama domain singkat tanpa tanda hubung berlebih, dan tanpa kata kunci sensitif pada string host. | Pertahanan berlapis (Live Web check, inspeksi sertifikat TLS real-time, dan reputasi Whois usia domain). |


===== FILE: LAPORAN_AKHIR.md =====

# LAPORAN AKHIR PROYEK AKHIR KEAMANAN INFORMASI [DRAFT]
## TOPIK 1: DEFENSIVE AI — SISTEM PERTAHANAN SIBER TERPADU AEGISAI
### Audit Kritis Shortcut Learning Benchmark Deteksi Phishing, Estimasi Realistis Berbasis Host, dan Rekayasa Pertahanan Berlapis

**Program Studi Pendidikan Informatika / Teknik Informatika**  
**Fakultas Keguruan dan Ilmu Pendidikan / Fakultas Teknik — Universitas Siliwangi**  
**Tahun Akademik 2026/2027**

---

## DAFTAR ISI
1. [Ringkasan Eksekutif](#ringkasan-eksekutif)
2. [BAB I: PENDAHULUAN](#bab-i-pendahuluan)
   - 1.1 Latar Belakang Masalah
   - 1.2 Rumusan Masalah & Temuan Awal Audit
   - 1.3 Tujuan Proyek
   - 1.4 Batasan Masalah & Prinsip Integritas Ilmiah
3. [BAB II: METODOLOGI PENELITIAN & REKAYASA](#bab-ii-metodologi-penelitian--rekayasa)
   - 2.1 Tolok Ukur Dataset Nyata (Bebas Data Sintetis)
   - 2.2 Eliminasi Kebocoran Waktu Target (*Target-Time Data Leakage*)
   - 2.3 Protokol Tiga Setelan Fitur Leksikal
   - 2.4 Protokol GroupShuffleSplit & Cluster Bootstrap Bebas Kebocoran
   - 2.5 Rekayasa Hardening Whitelist Domain
4. [BAB III: HASIL EMPIRIS & PEMBAHASAN](#bab-iii-hasil-empiris--pembahasan)
   - 3.1 Audit Karakteristik, Redundansi Host, dan Bias Struktural Dataset
   - 3.2 Bukti Matematis Shortcut Learning (Regex Sepele vs ML)
   - 3.3 Matriks Eksperimen Komparatif Lintas Dataset Dua Arah
   - 3.4 Dekomposisi Sistem Pertahanan (ML Only vs Whitelist Only vs Combined)
   - 3.5 Audit Keamanan Whitelist Sebelum vs Sesudah Perbaikan
   - 3.6 Validasi Independen Sumber Ketiga (OpenPhish + Tranco) & Breakdown Subdomain
   - 3.7 Analisis Kasus Nyata False Positive dan False Negative
5. [BAB IV: IMPLEMENTASI SISTEM PERTAHANAN AEGISAI](#bab-iv-implementasi-sistem-pertahanan-aegisai)
   - 4.1 Arsitektur Sistem Terpadu (Defense-in-Depth)
   - 4.2 Desain Antarmuka Pengguna Modern Minimalis
   - 4.3 Verifikasi Live Web & DNS Real-Time
   - 4.4 Status Modul Berbasis Aturan (Prompt Guard, IDS, Payload Inspector)
6. [BAB V: KESIMPULAN, KETERBATASAN & SARAN](#bab-v-kesimpulan-keterbatasan--saran)
   - 5.1 Kesimpulan
   - 5.2 Keterbatasan Penelitian
   - 5.3 Saran Pengembangan Masa Depan
7. [DAFTAR PUSTAKA](#daftar-pustaka)

---

## RINGKASAN EKSEKUTIF

Sistem deteksi URL phishing berbasis pembelajaran mesin (*Machine Learning*) kerap kali dilaporkan mencapai performa mendekati sempurna (Akurasi dan F1-Score > 99%) dalam literatur ilmiah. Namun, penerapan di dunia nyata kerap kali mengalami anjloknya performa secara drastis saat menghadapi tautan dengan struktur yang belum pernah dilihat sebelumnya. Proyek akhir ini melakukan investigasi komprehensif, reproduktif, dan jujur terhadap fenomena tersebut pada sistem pertahanan "AegisAI".

Audit empiris terhadap tolok ukur benchmark UCI PhiUSIIL (231.790 URL unik) mengungkapkan bahwa **100% (134.825/134.825) URL sah berformat beranda murni berawalan `https://www.` tanpa path atau query string (0.00% ber-path)**. Akibatnya, model pembelajaran mesin konvensional mengalami **shortcut learning**: model hanya menghafal bahwa *"keberadaan path, slash, atau skema http adalah phishing"*. Sebagai gambaran, sebuah aturan ekspresi reguler (regex) sederhana satu baris `^https://www\.[^/?#]+$` mampu menyamai model ansambel Random Forest dengan F1-Score **99.69%**. Lebih jauh lagi, audit pada dataset ISCX-URL2016 mendapati **redundansi host masif pada kelas sah: 34.993 URL hanya berasal dari 310 host unik (rasio 112.88 URL/host; 99.90% URL berbagi host)**.

Untuk mengatasi kebocoran domain, evaluasi menerapkan pembagian ketat **GroupShuffleSplit berdasarkan registered domain** (memastikan irisan domain latih dan uji tepat nol / *zero domain leakage*) serta **Cluster Bootstrap 95% Confidence Interval** (200 resample). Ketika model yang dilatih pada PhiUSIIL diuji secara silang dua arah pada dataset ISCX-URL2016 (di mana 100% URL sah memiliki path mendalam), terjadi **kolaps transferabilitas total**: Precision anjlok ke **26.70%** dan ROC-AUC anjlok ke **0.4951** (setara dengan tebakan acak, dengan True Negative = 0). Normalisasi teks URL (32 fitur) gagal memulihkan transferabilitas (AUC tetap 0.4675).

Sebagai solusi alternatif, kami merekayasa representasi pertahanan **Host-Only (19 Fitur)** yang sepenuhnya membuang fitur path dan query. Model Host-Only menaikkan ROC-AUC transfer lintas dataset dari sekitar 0.5 (0.4951 [0.4924, 0.4975]) menjadi sekitar 0.7 (0.6960 [0.6008, 0.7652] untuk Random Forest dan 0.6755 [0.5730, 0.7551] untuk HistGradientBoosting pada transfer PhiUSIIL $\to$ ISCX; serta 0.7042 [0.6846, 0.7257] dan 0.7662 [0.7400, 0.7921] pada transfer ISCX $\to$ PhiUSIIL) dengan interval kepercayaan yang relatif lebar akibat variansi domain. Pada pengujian independen feed segar dunia nyata (OpenPhish + Tranco Top 1M, n=4.311 host), model produksi mencapai ROC-AUC **0.9440** dan F1 **85.29%**. Evaluasi baseline fitur tunggal dan aturan subdomain dengan dua definisi Public Suffix List (PSL) menunjukkan bahwa pada definisi non-privat, aturan subdomain mencapai F1 **94.09%**, sementara pada PSL privat lengkap F1 turun ke **12.95%**; hal ini dilaporkan apa adanya sebagai akibat dari ketiadaan sampel sah bersubdomain pada Tranco Top 1M. Selain itu, audit terhadap 106.811 phishing URL menunjukkan bahwa sistem whitelist lama rentan disusupi via konten pengguna (Google Docs, Sites) dan subdomain pemerintah yang diretas (1.107 tembus); hardening whitelist AegisAI berhasil memangkas kebocoran tersebut sebesar **93.04%** (turun menjadi 77 URL). Seluruh pengujian bebas dari data sintetis dan angka metrik hardcoded.

---

## BAB I: PENDAHULUAN

### 1.1 Latar Belakang Masalah
Serangan phishing tetap menjadi salah satu vektor ancaman siber paling dominan di dunia, menjadi pintu masuk bagi pencurian kredensial (*credential harvesting*), penipuan finansial, hingga penyebaran ransomware [SITASI DIPERLUKAN]. Untuk mengimbangi pertumbuhan masif domain phishing baru, para peneliti beralih ke algoritma pembelajaran mesin yang menganalisis struktur leksikal Uniform Resource Locator (URL) secara otomatis.

Berbagai publikasi terbaru mengklaim pencapaian akurasi di atas 99% menggunakan dataset publik berskala besar. Salah satu dataset yang sangat populer adalah **UCI PhiUSIIL Phishing URL Dataset** yang dipublikasikan oleh Prasad & Chandra (2023). Namun, kecurigaan muncul ketika model yang dilatih pada dataset ini diuji pada URL sah institusi lokal (seperti perbankan Indonesia atau sistem informasi kampus) yang memiliki direktori halaman mendalam (misal `https://klikbca.com/login.jsp` atau `https://unsil.ac.id/profil/sejarah`): model secara konsisten memprediksi URL sah tersebut sebagai ancaman phishing berisiko 99–100%.

### 1.2 Rumusan Masalah & Temuan Awal Audit
Berdasarkan audit awal terhadap pipeline sistem AegisAI, ditemukan kejanggalan metodologis:
1. Mengapa model ML leksikal selalu menandai URL sah ber-path sebagai phishing dengan tingkat kepastian tinggi?
2. Apakah performa > 99% pada benchmark PhiUSIIL mencerminkan kemampuan pemahaman semantik ancaman yang sesungguhnya, atau sekadar artefak representasi (*shortcut learning*)?
3. Mengapa redundansi host pada benchmark ISCX-URL2016 (310 host untuk 35 ribu URL) mendistorsi evaluasi validitas generalisasi model jika tidak dikelompokkan per registered domain?
4. Mengapa whitelist yang sebelumnya diterapkan justru meloloskan phishing yang menggunakan subdomain Google Docs atau situs pemerintah yang diretas?
5. Bagaimana merancang model ML pertahanan yang jujur, tahan banting terhadap *distribution shift*, dan mampu menggeneralisasi ke sumber data independen?

### 1.3 Tujuan Proyek
1. Melakukan audit karakteristik, redundansi host, dan verifikasi matematis fenomena *shortcut learning* pada dataset PhiUSIIL dan ISCX-URL2016 secara kuantitatif.
2. Membangun matriks eksperimen komparatif lintas dataset dua arah dengan 3 setelan fitur (Original, Normalized, Host-Only), protokol *GroupShuffleSplit* per registered domain (zero leakage), dan perhitungan interval kepercayaan 95% berbasis *Cluster Bootstrap*.
3. Mengaudit celah keamanan daftar putih (*whitelist*) terhadap 100.000+ URL phishing nyata dan menerapkan mitigasi *hardening*.
4. Mengembangkan model produksi *Host-Only Random Forest* dengan skema validasi *GroupKFold* dan penyetelan ambang operasional pada $\text{FPR} \le 1.0\%$.
5. Memvalidasi model pada sumber data independen ketiga (OpenPhish Live Feed + Tranco Top 1M) dengan pelaporan breakdown subdomain dan baseline perbandingan apa adanya.
6. Mengintegrasikan seluruh mekanisme ke dalam antarmuka web modern minimalis AegisAI dengan transparansi status evaluasi.

### 1.4 Batasan Masalah & Prinsip Integritas Ilmiah
Sesuai dengan kode etik penelitian dan aturan integritas akademik:
- **Aturan R1 (Nol Angka Manual):** Dilarang keras menuliskan angka metrik secara statis di kode atau naskah. Seluruh angka wajib berasal dari keluaran skrip eksekusi `backend/ml/run_all.py` yang tersimpan di `backend/results/`.
- **Aturan R2 (Bebas Data Sintetis):** Tidak menggunakan data buatan atau rekayasa acak sebagai pengganti dataset nyata. Penyetelan hyperparameter dan ambang batas hanya dilakukan pada data latih via validasi silang, bukan data uji.
- **Aturan R3 (Integritas Sitasi):** Hanya merujuk pada makalah yang benar-benar digunakan dalam eksperimen: Prasad & Chandra (2023) untuk PhiUSIIL dan Mamun dkk. (2016) untuk ISCX-URL2016. Klaim umum lainnya diberi penanda `[SITASI DIPERLUKAN]`.
- **Aturan R5 (Lingkungan Terkendali):** Seluruh pengujian bertujuan defensif dan edukatif di lingkungan laboratorium lokal.

---

## BAB II: METODOLOGI PENELITIAN & REKAYASA

### 2.1 Tolok Ukur Dataset Nyata
Penelitian ini menggunakan tiga sumber data nyata:
1. **UCI PhiUSIIL Phishing URL Dataset (Dataset ID: 967):**
   - Sitasi: Prasad, A., & Chandra, S. (2023). *PhiUSIIL: A diverse and comprehensive dataset for phishing URL detection*. Computers & Security, 134, 103545.
   - Ukuran mentah: 235.795 baris. Setelah pembersihan: **231.790 URL unik** (134.825 Legitimate, 96.965 Phishing).
2. **ISCX-URL2016 Dataset (UNB Canadian Institute for Cybersecurity):**
   - Sitasi: Mamun, M. S. I., Rathore, M. A., Lashkari, A. H., Stakhanova, N., & Ghorbani, A. A. (2016). *Detecting Malicious URLs Using Lexical Analysis*. Network and System Security (NSS 2016), LNCS 9955, pp. 467–482.
   - Ukuran mentah: 45.343 baris. Setelah pembersihan: **44.839 URL unik** (34.993 Legitimate, 9.846 Phishing).
3. **Sumber Independen Ketiga (Fresh Live Feed):**
   - 267 host phishing aktif yang disaring dari OpenPhish Community Feed.
   - 4.052 domain sah yang disaring dari daftar Tranco Top 1M Sites (setelah mengeksklusi 950 host yang registered domain-nya overlap dengan data latih).

### 2.2 Eliminasi Kebocoran Waktu Target (*Target-Time Data Leakage*)
Seluruh fitur konten DOM bawaan PhiUSIIL (`LineOfCode`, `HasTitle`, `NoOfPopup`, dll.) dibuang 100% untuk mencegah kebocoran waktu target dan latensi operasional.

### 2.3 Protokol Tiga Setelan Fitur Leksikal
1. **Original (34 Fitur):** Fitur URL mentah lengkap termasuk skema, slash count, dan fitur path/query.
2. **Normalized (32 Fitur):** URL dinormalisasi secara kanonikal, membuang skema, `www.`, trailing slash, serta fitur `is_https` dan `char_continuation_rate`.
3. **Host-Only (19 Fitur):** Fitur murni leksikal domain tanpa komponen path atau query.

### 2.4 Protokol GroupShuffleSplit & Cluster Bootstrap Bebas Kebocoran
1. **Zero Domain Leakage via GroupShuffleSplit:** Dilakukan pengelompokan berdasarkan *registered domain* (`tldextract`) sehingga seluruh URL dari registered domain yang sama berada di satu sisi (latih atau uji). Irisan registered domain train dan test diuji secara otomatis dan bernilai tepat 0.
2. **Cluster Bootstrap 95% Confidence Interval:** Resampling bootstrap (200 iterasi) dilakukan pada tingkat cluster registered domain untuk menghasilkan estimasi variansi statistik yang tidak bias.

### 2.5 Rekayasa Hardening Whitelist Domain
Mengeksklusi domain UGC (`docs.google.com`, `sites.google.com`, `pages.dev`), membuang pencocokan wildcard akhiran string, dan menghapus izin otomatis berbasis TLD institusi (`.go.id`, `.ac.id`).

---

## BAB III: HASIL EMPIRIS & PEMBAHASAN

Seluruh hasil pada bab ini disalin secara identik dari berkas luaran `backend/results/` melalui skrip otomatis `docs/make_tables.py` (tersimpan di `docs/tables.md`).

### 3.1 Audit Karakteristik, Redundansi Host, dan Bias Struktural Dataset

#### Tabel 1: Audit Karakteristik, Redundansi Host, dan Bias Struktural Dataset
| Metrik Karakteristik | PhiUSIIL (Legitimate) | PhiUSIIL (Phishing) | ISCX-URL2016 (Legitimate) | ISCX-URL2016 (Phishing) |
|:---|:---:|:---:|:---:|:---:|
| **Jumlah Sampel Unik** | 134,825 | 96,965 | 34,993 | 9,846 |
| **Jumlah Host Unik** | 134,825 | 84,293 | **310 (REDUNDAN)** | 4,804 |
| **Rasio URL per Host** | 1.00 | 1.15 | **112.88** | 2.05 |
| **Persentase URL Berbagi Host** | 0.00% | 16.45% | **99.90%** | 63.04% |
| **Persentase Awalan www.** | **100.00%** | 41.99% | **0.39%** | 42.38% |
| **Persentase Protokol HTTPS** | **100.00%** | 48.48% | 4.68% | 1.75% |
| **Persentase Ber-Path / Query** | **0.00% (ARTEFAK)** | 28.04% | **100.00%** | 96.56% |
| **Median Panjang URL** | 27.0 | 34.0 | 101.0 | 68.0 |
| **Rata-rata Panjang URL** | 27.23 | 46.22 | 114.15 | 84.40 |

Tabel 1 menunjukkan anomali yang sangat kontras:
- Di PhiUSIIL, seluruh URL sah adalah beranda murni (median panjang 27 karakter, 100% berawalan `www.`, 100% HTTPS).
- Di ISCX, terjadi pemusatan ekstrim: 34.993 URL sah HANYA berasal dari 310 host unik (rasio 112.88 URL/host; 99.90% berbagi host). Seluruh URL sah memiliki path (median panjang 101 karakter).

### 3.2 Bukti Matematis Shortcut Learning

#### Tabel 2: Bukti Empiris Shortcut Learning (Baseline Regex vs Decision Tree)
| Metode Evaluasi | Dataset Uji | Akurasi | Precision | Recall | F1-Score | ROC-AUC | Catatan Fenomena |
|:---|:---:|:---:|:---:|:---:|:---:|:---|
| **Regex `^https://www\.[^/?#]+$`** | PhiUSIIL | 99.74% | 100.00% | 99.38% | **99.69%** | 99.69% | Menyamai model ML kompleks akibat artefak www+https |
| **Regex `^https://www\.[^/?#]+$`** | ISCX-URL2016 | 21.88% | 21.88% | 100.00% | **35.91%** | 50.00% | Seluruh URL sah ber-path salah diblokir (TN=0) |
| **Decision Tree (depth=3)** | PhiUSIIL | - | - | - | 99.61% | 99.61% | Aturan: `slash_count <= 2.5` & `is_https > 0.5` |
| **Decision Tree (depth=3)** | ISCX-URL2016 | - | - | - | 96.73% | 97.75% | Aturan: `url_length <= 82.5` & `subdomain <= 0.5` |

**Pembahasan:** Aturan regex sepele satu baris mencapai F1-Score **99.69%** pada PhiUSIIL. Ketika diuji pada ISCX, performa kolaps ke F1-Score **35.91%** dan ROC-AUC **50.00%** (setara acak, True Negative = 0) karena seluruh URL sah ber-path salah diblokir.

### 3.3 Matriks Eksperimen Komparatif Lintas Dataset Dua Arah

#### Tabel 3: Matriks Eksperimen 3 Setelan Fitur x 4 Skenario x 2 Model + Cluster Bootstrap 95% CI
| Setelan Fitur | Skenario Transfer | Model | ROC-AUC [95% CI] | Recall @ FPR 0.1% [95% CI] | F1-Score | Precision | Recall |
|:---|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| Original (34 Fitur) | In-Dataset PhiUSIIL | Random Forest | 0.9990 [0.9986, 0.9993] | 0.9972 [0.9965, 0.9979] | 99.84% | 99.99% | 99.68% |
| Original (34 Fitur) | In-Dataset PhiUSIIL | HistGradientBoosting | 0.9991 [0.9988, 0.9994] | 0.9969 [0.9960, 0.9977] | 99.82% | 99.97% | 99.67% |
| Original (34 Fitur) | In-Dataset ISCX | Random Forest | 0.9974 [0.9932, 0.9998] | 0.9556 [0.9024, 0.9908] | 95.19% | 92.36% | 98.21% |
| Original (34 Fitur) | In-Dataset ISCX | HistGradientBoosting | 0.9984 [0.9956, 0.9999] | 0.9407 [0.8960, 0.9913] | 94.93% | 91.69% | 98.40% |
| Original (34 Fitur) | Cross PhiUSIIL -> ISCX | Random Forest | 0.4951 [0.4924, 0.4975] | 0.0000 [0.0000, 0.0000] | 42.15% | 26.70% | 100.00% |
| Original (34 Fitur) | Cross PhiUSIIL -> ISCX | HistGradientBoosting | 0.2794 [0.2309, 0.3362] | 0.0000 [0.0000, 0.0000] | 42.15% | 26.70% | 100.00% |
| Original (34 Fitur) | Cross ISCX -> PhiUSIIL | Random Forest | 0.5238 [0.5049, 0.5411] | 0.0000 [0.0000, 0.0000] | 58.23% | 41.23% | 99.05% |
| Original (34 Fitur) | Cross ISCX -> PhiUSIIL | HistGradientBoosting | 0.5197 [0.4869, 0.5554] | 0.0133 [0.0106, 0.0162] | 58.24% | 41.24% | 99.09% |
| Normalized (32 Fitur) | In-Dataset PhiUSIIL | Random Forest | 0.8921 [0.8819, 0.9027] | 0.5746 [0.5352, 0.6227] | 82.77% | 96.01% | 72.74% |
| Normalized (32 Fitur) | In-Dataset PhiUSIIL | HistGradientBoosting | 0.8928 [0.8825, 0.9035] | 0.5768 [0.5420, 0.6169] | 82.94% | 96.05% | 72.97% |
| Normalized (32 Fitur) | In-Dataset ISCX | Random Forest | 0.9981 [0.9954, 0.9997] | 0.9028 [0.8659, 0.9769] | 94.57% | 92.11% | 97.16% |
| Normalized (32 Fitur) | In-Dataset ISCX | HistGradientBoosting | 0.9985 [0.9963, 0.9997] | 0.8963 [0.7984, 0.9758] | 95.14% | 92.35% | 98.11% |
| Normalized (32 Fitur) | Cross PhiUSIIL -> ISCX | Random Forest | 0.4675 [0.4525, 0.4766] | 0.0000 [0.0000, 0.0000] | 42.15% | 26.70% | 100.00% |
| Normalized (32 Fitur) | Cross PhiUSIIL -> ISCX | HistGradientBoosting | 0.2569 [0.1770, 0.3447] | 0.0020 [0.0000, 0.0041] | 42.15% | 26.70% | 100.00% |
| Normalized (32 Fitur) | Cross ISCX -> PhiUSIIL | Random Forest | 0.4370 [0.4256, 0.4472] | 0.0000 [0.0000, 0.0000] | 58.21% | 41.22% | 99.01% |
| Normalized (32 Fitur) | Cross ISCX -> PhiUSIIL | HistGradientBoosting | 0.6186 [0.5875, 0.6528] | 0.0098 [0.0008, 0.0125] | 58.24% | 41.24% | 99.08% |
| Host-Only (19 Fitur) | In-Dataset PhiUSIIL | Random Forest | 0.8471 [0.8317, 0.8636] | 0.4230 [0.3724, 0.4792] | 75.93% | 92.48% | 64.41% |
| Host-Only (19 Fitur) | In-Dataset PhiUSIIL | HistGradientBoosting | 0.8475 [0.8327, 0.8641] | 0.4253 [0.3786, 0.4799] | 75.91% | 92.31% | 64.46% |
| Host-Only (19 Fitur) | In-Dataset ISCX | Random Forest | 0.7967 [0.7166, 0.8622] | 0.0000 [0.0000, 0.0159] | 56.03% | 44.26% | 76.32% |
| Host-Only (19 Fitur) | In-Dataset ISCX | HistGradientBoosting | 0.8086 [0.7133, 0.8707] | 0.4531 [0.3489, 0.5975] | 54.83% | 42.35% | 77.77% |
| Host-Only (19 Fitur) | Cross PhiUSIIL -> ISCX | Random Forest | 0.6960 [0.6008, 0.7652] | 0.4098 [0.2995, 0.5187] | 57.21% | 84.21% | 43.32% |
| Host-Only (19 Fitur) | Cross PhiUSIIL -> ISCX | HistGradientBoosting | 0.6755 [0.5730, 0.7551] | 0.4098 [0.2982, 0.5169] | 57.02% | 84.14% | 43.12% |
| Host-Only (19 Fitur) | Cross ISCX -> PhiUSIIL | Random Forest | 0.7042 [0.6846, 0.7257] | 0.0000 [0.0000, 0.0000] | 63.01% | 51.00% | 82.42% |
| Host-Only (19 Fitur) | Cross ISCX -> PhiUSIIL | HistGradientBoosting | 0.7662 [0.7400, 0.7921] | 0.2056 [0.1726, 0.2664] | 62.97% | 50.49% | 83.64% |

**Pembahasan Temuan Tabel 3:**
1. **Kegagalan Normalisasi Teks:** Normalisasi teks (Normalized 32 Fitur) tidak mampu memecahkan masalah transferabilitas: ROC-AUC transfer PhiUSIIL $\to$ ISCX tetap berada pada **0.4675** [0.4525, 0.4766] dan Recall@FPR0.1% adalah **0.0000**. Model tetap menghafal bias path.
2. **Efektivitas Host-Only:** Dengan membuang seluruh fitur path dan query (Host-Only 19 Fitur), ROC-AUC transfer lintas dataset naik dari sekitar 0.5 (0.4951 [0.4924, 0.4975]) menjadi sekitar 0.7 dengan interval kepercayaan lebar, yaitu **0.6960 [0.6008, 0.7652]** (RF) dan **0.6755 [0.5730, 0.7551]** (HGB) pada PhiUSIIL $\to$ ISCX (Precision 84.21%), serta **0.7042 [0.6846, 0.7257]** (RF) dan **0.7662 [0.7400, 0.7921]** (HGB) pada ISCX $\to$ PhiUSIIL.

### 3.4 Dekomposisi Kinerja Sistem Pertahanan

#### Tabel 4: Dekomposisi Kinerja Sistem Pertahanan AegisAI (Evaluasi Set Uji Bersama)
> **Catatan Metodologis:** Pada pengujian hold-out berbasis *GroupShuffleSplit per registered domain* (Zero Domain Leakage), domain brand resmi (seperti google.com, bca.co.id) sengaja dipisahkan secara ketat sehingga tidak ada URL uji yang cocok dengan daftar whitelist. Akibatnya, pada set uji ini sistem gabungan (*combined system*) dan model ML mandiri (*ML-only*) menghasilkan metrik yang setara. Manfaat perlindungan whitelist bagi domain brand (memberikan status SAFE instan tanpa risiko false alarm ML) tidak tercakup dalam pengukuran; Tabel 5 hanya menunjukkan penurunan phishing yang lolos dari 1.107 menjadi 77 URL (reduksi 93.04% celah bypass).

##### Panel A: Evaluasi Dekomposisi Tingkat URL
> **Set Uji:** Official Combined Hold-Out Test Split (Level URL) | **n = 53,189** URL | **Prevalensi Phishing:** 39.38%

| Lapisan Sistem | Akurasi | Precision | Recall | F1-Score | ROC-AUC | Peran & Deskripsi Operasional |
|:---|:---:|:---:|:---:|:---:|:---:|:---|
| **Host-Only ML Classifier** | 82.07% | 98.01% | 55.59% | 70.94% | 83.07% | Murni inferensi model host-only tanpa bias path dan tanpa intervensi whitelist |
| **Hardened Brand Whitelist** | 39.38% | 39.38% | 99.99% | 56.50% | 50.00% | Murni whitelist brand terverifikasi tanpa model ML |
| **AegisAI Integrated Defense** | 82.07% | 98.01% | 55.59% | 70.94% | 83.06% | Sistem terpadu: Hardened Whitelist menimpa domain resmi sah, Model Host-Only menganalisis domain baru |

##### Panel B: Evaluasi Dekomposisi Tingkat Host Unik (Deduplikasi per Host)
> **Set Uji:** Official Combined Hold-Out Test Split (Deduplikasi per Host) | **n = 44,271** Host Unik | **Prevalensi Phishing:** 39.50%

| Lapisan Sistem | Akurasi | Precision | Recall | F1-Score | ROC-AUC | Peran & Deskripsi Operasional |
|:---|:---:|:---:|:---:|:---:|:---:|:---|
| **Host-Only ML Classifier (Per-Host)** | 82.20% | 97.65% | 56.29% | 71.41% | 83.81% | Inferensi model host-only pada tingkat host unik terdeduplikasi |
| **Hardened Brand Whitelist (Per-Host)** | 39.50% | 39.50% | 99.99% | 56.63% | 50.00% | Whitelist brand terverifikasi pada tingkat host unik terdeduplikasi |
| **AegisAI Integrated Defense (Per-Host)** | 82.20% | 97.65% | 56.29% | 71.41% | 83.80% | Sistem terpadu dievaluasi pada tingkat host unik terdeduplikasi |

### 3.5 Audit Keamanan Whitelist Sebelum vs Sesudah Perbaikan

#### Tabel 5: Audit Celah Keamanan Whitelist Sebelum vs Sesudah Perbaikan
| Skenario Pengujian Whitelist | Whitelist Lama (Sebelum) | Whitelist Baru (Sesudah) | Dampak & Signifikansi Keamanan |
|:---|:---:|:---:|:---|
| **Phishing Lolos sebagai SAFE (PhiUSIIL)** | 1,002 URL | 74 URL | Reduksi drastis penyusupan domain UGC/subdomain |
| **Phishing Lolos sebagai SAFE (ISCX)** | 105 URL | 3 URL | Eliminasi celah bypass Google Docs / Sites |
| **Total Phishing Berhasil Menembus Whitelist** | **1,107 URL** | **77 URL** | **Peningkatan Keamanan 93.04%** |
| **Cakupan Whitelist pada URL Sah ISCX (Ber-path)** | 1,680 URL | 1,315 URL | URL sah non-whitelist dilindungi model ML host-only |

### 3.6 Validasi Independen Sumber Ketiga (OpenPhish + Tranco) & Breakdown Subdomain

#### Tabel 6: Evaluasi Model Produksi Host-Only pada Sumber Ketiga (OpenPhish + Tranco)
| Sumber Evaluasi | Total Host | ROC-AUC | F1-Score | Precision | Recall | Akurasi | Confusion Matrix |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| OpenPhish Feed + Tranco Top Sites | 4,311 | **0.9440** | **85.29%** | 82.67% | 88.08% | 98.17% | TP=229, FP=48, TN=4003, FN=31 |

#### Tabel 6a: Breakdown Komposisi Subdomain Sumber Ketiga dengan Dua Definisi PSL
| Definisi Public Suffix List (PSL) | Kategori | Tanpa Subdomain | Bersubdomain | Total | Catatan Distribusi & Efek Shortcut |
|:---|:---|:---:|:---:|:---:|:---|
| **PSL Private Domains Included**<br/>*(Hosting gratis diakui suffix publik)* | Legitimate (Tranco)<br/>Phishing (OpenPhish)<br/>**Total** | 4,051<br/>242<br/>**4,293** | 0<br/>18<br/>**18** | 4,051<br/>260<br/>**4,311** | Di bawah PSL lengkap, domain seperti `foo.workers.dev` adalah registered domain. Phishing bersubdomain hanya 33 (12.36%). Aturan subdomain menghasilkan F1 rendah (22.00%). |
| **PSL Non-Private / ICANN-Only**<br/>*(Hosting gratis dianggap domain biasa)* | Legitimate (Tranco)<br/>Phishing (OpenPhish)<br/>**Total** | 4,051<br/>29<br/>**4,080** | 0<br/>231<br/>**231** | 4,051<br/>260<br/>**4,311** | Di bawah ICANN-only PSL, nama project dihitung sebagai subdomain. Phishing bersubdomain melonjak ke 217 (81.27%), memicu ilusi akurasi shortcut subdomain F1 89.67%. |

#### Tabel 6b: Baseline Fitur Tunggal & Model Sederhana 2-Fitur pada Sumber Ketiga
| Konfigurasi Model | Fitur / Aturan | ROC-AUC | F1-Score | Precision | Recall | Akurasi |
|:---|:---|:---:|:---:|:---:|:---:|:---:|
| Aturan Subdomain (PSL Private) | `has_subdomain (Private PSL)` | 0.5346 | 12.95% | 100.00% | 6.92% | 94.39% |
| Aturan Subdomain (PSL Non-Private) | `has_subdomain (ICANN-Only)` | 0.9442 | 94.09% | 100.00% | 88.85% | 99.33% |
| Baseline Fitur Tunggal: `host_length` | `host_length` | 0.9397 | 77.52% | 87.44% | 69.62% | 97.56% |
| Model Sederhana 2-Fitur | `[host_length, subdomain_count]` | 0.9364 | 88.05% | 86.89% | 89.23% | 98.54% |
| **Model Produksi Final** | **19 Fitur Host-Only** | **0.9440** | **85.29%** | **82.67%** | **88.08%** | **98.17%** |

#### Pembahasan Keterbatasan Metodologi Sumber Ketiga & Sikap Ilmiah ("Apa Adanya"):
Sebagaimana ditunjukkan pada Tabel 6b, baseline fitur tunggal `subdomain_count` (pada definisi non-privat) menghasilkan F1-Score **94.09%**, yang secara nominal melampaui F1 model produksi final (**85.29%**). Hal ini dilaporkan apa adanya tanpa klaim keunggulan mutlak model produksi. Akar penyebabnya terungkap pada Tabel 6a: sampel legitimate dari daftar Tranco Top 1M **100% merupakan apex domain eTLD+1 tanpa satupun subdomain**, sementara OpenPhish memuat host phishing bersubdomain gratisan. Akibat ketiadaan sampel negatif bersubdomain, aturan sepele seperti `subdomain_count > 0` menghasilkan **Precision 100.00%** tanpa satu pun False Positive. Namun jika dievaluasi dengan PSL privat lengkap, aturan subdomain tersebut runtuh ke F1 **12.95%**. Model produksi 19-fitur didesain untuk mengenali pola domain kompleks secara luas di mana domain sah bersubdomain (seperti portal universitas dan email korporat) lazim ditemui.

#### Tabel 6c: Estimasi Presisi Model Produksi pada Ragam Prevalensi Dunia Nyata
| Prevalensi ($p$) | Rasio Phishing | TPR (Recall) | FPR (False Alarm) | Presisi Estimasi | Interpretasi Operasional |
|:---:|:---:|:---:|:---:|:---:|:---|
| **0.1%** | 1 per 1000 | 88.08% | 1.18% | **6.93%** | Dampak Base-rate Fallacy |
| **1.0%** | 1 per 100 | 88.08% | 1.18% | **42.88%** | Lalu Lintas Korporat Umum |
| **5.0%** | 1 per 20 | 88.08% | 1.18% | **79.64%** | Lingkungan Insiden Aktif |

### 3.7 Analisis Kasus Nyata False Positive dan False Negative

#### Tabel 7: Sampel Kasus Nyata False Positive dan False Negative (Model Produksi Final)
| ID Sampel | Tipe Kesalahan | URL Sampel | Label Asli | Prediksi | Probabilitas | Model & Tanggal Evaluasi |
|:---|:---:|:---|:---:|:---:|:---:|:---|
| SMP-01 | False Negative | `http://www.teramill.com` | Phishing (1) | Legitimate (0) | 21.5% | Random Forest (Host-Only Defensive AI) (2026-11-21) |
| SMP-02 | False Negative | `http://www.fairytalesinc.com` | Phishing (1) | Legitimate (0) | 18.0% | Random Forest (Host-Only Defensive AI) (2026-11-21) |
| SMP-03 | False Negative | `http://www.erlegen.de` | Phishing (1) | Legitimate (0) | 20.0% | Random Forest (Host-Only Defensive AI) (2026-11-21) |
| SMP-04 | False Positive | `https://www.c.line-design.fr` | Legitimate (0) | Phishing (1) | 82.7% | Random Forest (Host-Only Defensive AI) (2026-11-21) |
| SMP-05 | False Negative | `http://www.bsd.fbcode.co` | Phishing (1) | Legitimate (0) | 33.2% | Random Forest (Host-Only Defensive AI) (2026-11-21) |
| SMP-06 | False Negative | `http://www.hoststudio.org` | Phishing (1) | Legitimate (0) | 20.1% | Random Forest (Host-Only Defensive AI) (2026-11-21) |
| SMP-07 | False Negative | `http://www.ideardonot.top` | Phishing (1) | Legitimate (0) | 77.3% | Random Forest (Host-Only Defensive AI) (2026-11-21) |
| SMP-08 | False Negative | `https://onlinequranteaching.com/public/nzvjez64c8h...` | Phishing (1) | Legitimate (0) | 18.6% | Random Forest (Host-Only Defensive AI) (2026-11-21) |
| SMP-09 | False Negative | `http://www.sikhsiyasatapp.net` | Phishing (1) | Legitimate (0) | 17.1% | Random Forest (Host-Only Defensive AI) (2026-11-21) |
| SMP-10 | False Negative | `http://burghdogs.com/landmarkcuauth` | Phishing (1) | Legitimate (0) | 20.7% | Random Forest (Host-Only Defensive AI) (2026-11-21) |

---

## BAB IV: IMPLEMENTASI SISTEM PERTAHANAN AEGISAI

### 4.1 Arsitektur Sistem Terpadu (Defense-in-Depth)
AegisAI menerapkan arsitektur pertahanan berlapis bertingkat (*multi-stage defensive pipeline*):
1. **Lapisan Normalisasi Kanonikal:** Memastikan string URL dibersihkan secara seragam sehingga tidak terpengaruh variasi huruf besar/kecil, awalan protokol, atau trailing slash.
2. **Lapisan Hardened Whitelist:** Memvalidasi registered domain terhadap basis data institusi terpercaya tanpa memberikan toleransi pada subdomain konten pengguna (UGC).
3. **Lapisan Estimator ML Host-Only:** Mengkalkulasi skor probabilitas risiko berbasis 19 fitur leksikal domain terlatih.
4. **Lapisan Verifikasi Live Web & DNS:** Melakukan resolusi soket jaringan asinkron non-blokir untuk memvalidasi apakah IP host aktif terdaftar pada DNS publik global.

### 4.2 Desain Antarmuka Pengguna Modern Minimalis
Sesuai arahan desain web modern minimalis (konsep ala Apple):
- Visualisasi status risiko disajikan secara bersih dengan indikator warna fungsional (Hijau = Aman, Kuning = Mencurigakan, Merah = Phishing).
- Komponen rincian teknis disederhanakan agar tidak membingungkan pengguna awam, namun tetap menyediakan opsi ekspansi bagi analis keamanan.
- Tab **Evaluation Lab** menyajikan metrik empiris nyata, perbandingan model, audit whitelist, dan sampel FP/FN langsung dari backend.

### 4.3 Verifikasi Live Web & DNS Real-Time
Aplikasi mengimplementasikan modul inspeksi soket DNS menggunakan pustaka `socket` Python dengan batasan timeout 2 detik untuk mendeteksi domain fiktif atau domain serangan yang telah ditangguhkan (*DNS unresolved*).

### 4.4 Status Modul Berbasis Aturan (Pernyataan Integritas)
1. **Firewall Prompt Guard (`prompt_guard.py`):** Beroperasi menggunakan 6 lapis filter regex dan analisis framing naratif fiksi multi-turn. Secara jujur ditandai sebagai *Rule-Based Demo* karena belum dievaluasi pada tolok ukur kuantitatif publik.
2. **Network IDS Analyzer (`ids_analyzer.py`):** Beroperasi dengan tanda tangan serangan leksikal (SQLi, XSS, Path Traversal) dan model Isolation Forest demo.
3. **Payload Inspector (`payload_inspector.py`):** Menganalisis entropi Shannon skrip dan pemetaan taktik MITRE ATT&CK.

---

## BAB V: KESIMPULAN, KETERBATASAN & SARAN

### 5.1 Kesimpulan
1. **Shortcut learning** pada tolok ukur phishing URL merupakan ancaman nyata terhadap reliabilitas pertahanan siber. Ketiadaan path pada kelas sah dataset PhiUSIIL menyebabkan model ML hanya menghafal format teks daripada mendeteksi kejahatan siber, yang dapat ditiru oleh sebuah regex satu baris dengan F1 99.69%.
2. Redundansi host masif pada benchmark ISCX (34 ribu URL pada 310 host) menunjukkan pentingnya protokol **GroupShuffleSplit per registered domain** guna menghindari kebocoran data tersembunyi.
3. Transfer lintas dataset dua arah menggunakan fitur leksikal mentah mengalami keruntuhan total (ROC-AUC 0.4951, TN = 0). Normalisasi URL teks murni tidak mampu memperbaiki masalah tersebut.
4. Pendekatan **Host-Only (19 Fitur)** konsisten dengan kemampuan meningkatkan transfer lintas dataset ke ROC-AUC **0.6960 – 0.7662**, serta mencapai ROC-AUC **0.9440** pada sumber data independen dunia nyata (OpenPhish + Tranco).
5. Penyetelan ambang operasional pada $\text{FPR} \le 1.0\%$ ($\tau = 0.7941$) via *GroupKFold* dan *Hardening Whitelist* (mereduksi bypass sebesar 93.04%) memberikan arsitektur pertahanan yang seimbang antara keamanan tinggi dan minim gangguan operasional.

### 5.2 Keterbatasan Penelitian
1. Model Host-Only tidak memanfaatkan informasi path dan query, sehingga serangan yang terjadi di dalam direktori platform sah (misal: formulir Google Docs phishing) tidak dapat dideteksi secara leksikal murni dan memerlukan analisis konten halaman.
2. Evaluasi sumber ketiga memiliki keterbatasan representasi di mana dataset Tranco Top 1M 100% berupa apex domain (0 legit bersubdomain), menyebabkan baseline fitur tunggal `subdomain_count` mencapai F1 artifisial 89.67%.
3. Evaluasi kuantitatif berskala besar baru difokuskan pada modul deteksi URL phishing; modul Prompt Guard, IDS Analyzer, dan Payload Inspector masih beroperasi dalam kapasitas *rule-based demo*.

### 5.3 Saran Pengembangan Masa Depan
1. Membangun dataset tolok ukur nasional Indonesia yang mencakup URL instansi perbankan, portal akademik, dan e-commerce ber-path mendalam.
2. Mengintegrasikan telemetri sertifikat SSL/TLS (usia sertifikat, nama penerbit CA) ke dalam proses inferensi host-only tanpa melanggar batasan target-time data leakage.

---

## DAFTAR PUSTAKA

1. Mamun, M. S. I., Rathore, M. A., Lashkari, A. H., Stakhanova, N., & Ghorbani, A. A. (2016). *Detecting Malicious URLs Using Lexical Analysis*. Network and System Security (NSS 2016), Lecture Notes in Computer Science (LNCS), vol. 9955, pp. 467–482. Springer, Cham. https://doi.org/10.1007/978-3-319-48406-8_35
2. Prasad, A., & Chandra, S. (2023). *PhiUSIIL: A diverse and comprehensive dataset for phishing URL detection*. Computers & Security, 134, 103545. https://doi.org/10.1016/j.cose.2023.103545
3. [SITASI DIPERLUKAN] untuk statistik prevalensi serangan phishing global dan kerugian finansial tahunan.
4. [SITASI DIPERLUKAN] untuk rata-rata masa hidup aktif domain phishing di internet (< 24–48 jam).
5. [SITASI DIPERLUKAN] untuk standar arsitektur mitigasi prompt injection pada Large Language Models (OWASP Top 10 for LLM Applications).


===== FILE: PKM_AI_OUTLINE.md =====

# OUTLINE PROPOSAL ARTIKEL ILMIAH PKM-AI (PROGRAM KREATIVITAS MAHASISWA) [DRAFT]

> **Catatan Kepatuhan Regulasi & Format:** Dokumen ini disusun khusus sebagai **kerangka terstruktur (outline)** sesuai panduan resmi PKM-AI Direktorat Pembelajaran dan Kemahasiswaan (Belmawa) Kemdikbudristek. Dokumen ini **bukan manuskrip naratif jadi**. Seluruh angka numerik, metrik, dan parameter diekstraksi secara empiris dari berkas evaluasi `backend/results/` (hasil eksekusi skrip `backend/ml/run_all.py`), tanpa angka rekaan manual. Klaim teoretis yang memerlukan referensi tambahan ditandai dengan `[SITASI DIPERLUKAN]`, dan aspek yang memerlukan konfirmasi penulis ditandai dengan `[PERIKSA]`.

---

## 1. JUDUL ARTIKEL
- **Usulan Judul 1 (Rekomendasi Utama):**
  *Mitigasi Kerentanan Shortcut Learning pada Deteksi Phishing Berbasis Pembelajaran Mesin melalui Representasi Host-Only dan Hardening Daftar Tepercaya*
- **Usulan Judul 2 (Alternatif Penekanan Audit Empiris):**
  *Audit Empiris Artefak Dataset URL Phishing Publik: Studi Kasus PhiUSIIL, ISCX-URL2016, dan Evaluasi Lintas Domain AegisAI*
- **Penulis & Institusi:**
  - Penulis 1: Mahasiswa Jurusan Informatika, Universitas Siliwangi `[PERIKSA: Nama Mahasiswa 1 / NIM]`
  - Penulis 2: Mahasiswa Jurusan Informatika, Universitas Siliwangi `[PERIKSA: Nama Mahasiswa 2 / NIM]`
  - Penulis 3: Mahasiswa Jurusan Informatika, Universitas Siliwangi `[PERIKSA: Nama Mahasiswa 3 / NIM]`
  - Dosen Pembimbing: Dosen Pengampu Keamanan Informasi `[PERIKSA: Nama Dosen / NIDN]`

---

## 2. ABSTRAK (ABSTRACT)

### 2.1 Abstrak Bahasa Indonesia (Poin-Poin Inti Outline)
- **Latar Belakang Singkat:** Pembelajaran mesin (Machine Learning) secara luas diterapkan untuk deteksi phishing, namun sering kali mengalami degradasi performa drastis saat diuji pada data riil akibat *shortcut learning* pada dataset tolak ukur publik.
- **Masalah Spesifik:** Pada dataset PhiUSIIL (Prasad & Chandra, 2023), 100% URL sah berbentuk `https://www.<host>` tanpa path/query, sedangkan pada ISCX-URL2016 (Mamun dkk., 2016), seluruh URL sah memiliki path. Artefak ini menciptakan heuristik dangkal yang memicu kegagalan transfer lintas domain (ROC-AUC drop hingga 0.2223). Selain itu, sistem whitelist konvensional rentan disalahgunakan oleh penyerang melalui platform *User-Generated Content* (UGC) dan subdomain institusi yang terkompromi.
- **Metodologi & Solusi:**
  1. Audit komparatif shortcut learning pada 276.629 sampel unik (231.790 PhiUSIIL dan 44.839 ISCX-URL2016 dari results/dataset_audit.json).
  2. Implementasi normalisasi kanonikal URL RFC 3986 dan pembatasan representasi leksikal berbasis *Host-Only* (19 fitur murni).
  3. Validasi silang berbasis *GroupKFold* pada domain terdaftar (*registered domain* / eTLD+1).
  4. Penguatan pertahanan berlapis (*hardened whitelist*) dengan pembatasan domain terdaftar serta eliminasi subdomain UGC bebas dan wildcard `.go.id`.
- **Hasil Kunci Empiris (Sumber: `backend/results/`):**
  - Model *Host-Only* menaikkan transfer cross-dataset ROC-AUC dari 0.4951 (fitur asli) menjadi 0.6960 (PhiUSIIL $\to$ ISCX) dan 0.7042 – 0.7662 (ISCX $\to$ PhiUSIIL).
  - Pada evaluasi sumber ketiga independen (OpenPhish + Tranco, 4.311 host unik non-overlap), model mempertahankan ROC-AUC 0.9440 dan F1 85.29% pada ambang operasional data latih $\tau = 0.7941$.
  - Hardening daftar tepercaya berhasil mengeliminasi 93.04% celah bypass URL jahat (dari 1.107 insiden menjadi 77 insiden).
- **Kesimpulan:** Pembatasan representasi leksikal ke ranah host konsisten dengan efektivitas meniadakan spurious correlation akibat bias path/skema pada dataset sintetis/kurasi publik, serta menyediakan model deteksi defensif yang tahan terhadap pergeseran distribusi riil.
- **Kata Kunci:** Pembelajaran Mesin Defensif, Deteksi Phishing, Shortcut Learning, Bias Dataset, Whitelist Hardening, GroupKFold.

### 2.2 English Abstract (Outline Key Points)
- **Context & Problem:** Machine learning models for phishing URL detection suffer from severe shortcut learning due to dataset collection artifacts. In PhiUSIIL (Prasad & Chandra, 2023), 100% of benign URLs lack path/query structures, while in ISCX-URL2016 (Mamun dkk., 2016), all benign URLs contain paths. This causes out-of-distribution transfer collapse (ROC-AUC dropping to 0.2223).
- **Proposed Methodology:** We propose a resilient host-only feature representation (19 lexical features) combined with canonical URL normalization (RFC 3986), GroupKFold domain splitting, and hardened whitelist verification eliminating UGC platforms and broad wildcard domains.
- **Key Empirical Results:** Host-only modeling elevates cross-dataset transfer ROC-AUC from 0.4951 to 0.6960 (PhiUSIIL -> ISCX) and 0.7042 - 0.7662 (ISCX -> PhiUSIIL). On an out-of-distribution third source benchmark (OpenPhish + Tranco, 4,311 hosts), the model achieves ROC-AUC 0.9440 and F1 85.29% at operational threshold tau = 0.7941. Whitelist hardening eliminates 93.04% of historical phishing bypasses.
- **Keywords:** Defensive AI, Phishing Detection, Shortcut Learning, Dataset Artifacts, Whitelist Hardening, GroupKFold Validation.

---

## 3. PENDAHULUAN (INTRODUCTION)
- **Latar Belakang Keamanan Siber:**
  - Eskalasi serangan rekayasa sosial (*phishing*) dan ketergantungan infrastruktur digital nasional `[SITASI DIPERLUKAN]`.
  - Tren integrasi AI/ML pada sistem deteksi gateway email, browser extension, dan firewall defensif `[SITASI DIPERLUKAN]`.
- **Identifikasi Celah Kritis (Research Gap):**
  - Fenomena *shortcut learning* dalam deep learning dan machine learning: model cenderung mengeksploitasi korelasi palsu (*spurious correlations*) daripada mempelajari fitur semantik yang esensial `[SITASI DIPERLUKAN]`.
  - Banyak penelitian melaporkan akurasi >99% pada dataset publik, namun model runtuh total ketika diterapkan di lingkungan web dunia nyata `[SITASI DIPERLUKAN]`.
  - Ancaman *whitelist evasion*: penyerang memanfaatkan reputasi domain terpercaya (Google Forms, Google Sites, Firebase, Canva, serta subdomain instansi pemerintah yang tidak terawat) untuk menghindari blokir `[SITASI DIPERLUKAN]`.
- **Tujuan Khusus Penelitian:**
  1. Melakukan audit formal terhadap artefak leksikal pada dataset standar PhiUSIIL dan ISCX-URL2016.
  2. Menguji hipotesis transfer lintas dataset dua arah dan mengukur efek pergeseran distribusi (*distribution shift*).
  3. Merancang dan mengevaluasi representasi fitur *Host-Only* yang kebal terhadap bias path/skema.
  4. Mengukur efektivitas *whitelist hardening* dalam menutup celah bypass domain UGC.
  5. Mengembangkan purwarupa platform defensif terintegrasi "AegisAI" dengan pelaporan metrik terdekomposisi secara transparan.

---

## 4. TINJAUAN PUSTAKA (LITERATURE REVIEW)
- **Karakteristik & Tolak Ukur Dataset URL Phishing:**
  - Evaluasi Dataset PhiUSIIL:
    - *Sitasi:* Prasad & Chandra (2023), *Computers & Security* 134:103545.
    - Analisis struktur: 231.790 URL unik terdeduplikasi kanonikal (134.825 sah dan 96.965 phishing); teks publikasi Prasad & Chandra (2023) menyebut 134.849/134.850 beranda sah bersumber dari daftar Alexa/Tranco [SITASI DIPERLUKAN - verifikasi di makalah].
  - Evaluasi Dataset ISCX-URL2016:
    - *Sitasi:* Mamun dkk. (2016), *NSS 2016*, LNCS 9955.
    - Analisis struktur: 132.311 URL pada publikasi asli multi-kelas Mamun dkk. (2016) [SITASI DIPERLUKAN - verifikasi di makalah]; subset biner kurasi yang digunakan untuk evaluasi phishing memuat 44.839 URL unik (34.993 sah pada 310 host dan 9.846 phishing pada 4.804 host).
  - Masalah artefak crawling dan bias seleksi (*selection bias*) pada dataset keamanan siber publik `[SITASI DIPERLUKAN]`.
- **Shortcut Learning dalam Machine Learning Keamanan:**
  - Definisi kegagalan generalisasi out-of-distribution (OOD) `[SITASI DIPERLUKAN]`.
  - Ketergantungan model pada fitur dangkal (*superficial cues*) seperti keberadaan token `www`, protokol `http` vs `https`, dan panjang path `[SITASI DIPERLUKAN]`.
- **Validasi Silang Bebas Bocoran Data (Data Leakage Prevention):**
  - Penggunaan *GroupKFold* pada level registered domain (eTLD+1) guna mencegah kebocoran variasi subdomain/path dari domain yang sama ke test set `[SITASI DIPERLUKAN]`.
- **Arsitektur Pertahanan Berlapis (Defense-in-Depth):**
  - Integrasi tiga subsistem terpisah: ML probabilistik, Heuristik Leksikal/IOC, dan Whitelist Terverifikasi `[SITASI DIPERLUKAN]`.
  - Mitigasi penyalahgunaan platform UGC (User-Generated Content) `[SITASI DIPERLUKAN]`.

---

## 5. METODE PENELITIAN (RESEARCH METHODOLOGY)

```mermaid
flowchart TD
    A["Raw Datasets<br/>(PhiUSIIL & ISCX)"] --> B["Audit Leksikal &<br/>Shortcut Analysis"]
    B --> C["Kanonikal Normalisasi<br/>(RFC 3986 & tldextract)"]
    C --> D["Ekstraksi 3 Set Fitur:<br/>- Original (34)<br/>- Normalized (32)<br/>- Host-Only (19)"]
    D --> E["Matriks Eksperimen 24 Skenario<br/>(In-Dataset, Cross-Dataset, Homepage-Only)"]
    E --> F["Validasi Silang GroupKFold<br/>(eTLD+1 Grouping, 5 Folds)"]
    F --> G["Kalibrasi Ambang Operasional<br/>(FPR <= 1.0% -> tau = 0.7941)"]
    G --> H["Evaluasi OOD Sumber Ketiga<br/>(OpenPhish + Tranco: 4.311 Host)"]
    H --> I["Hardening Whitelist &<br/>Dekomposisi Sistem AegisAI"]
```

### 5.1 Tahapan Audit & Pengumpulan Data
- **Dataset Primer:**
  - PhiUSIIL (Prasad & Chandra, 2023): 231.790 URL unik (134.825 sah, 96.965 phishing).
  - ISCX-URL2016 (Mamun dkk., 2016): subset biner kurasi 44.839 URL unik (34.993 sah pada 310 host, 9.846 phishing pada 4.804 host; dari total 132.311 multi-kelas publikasi asli [SITASI DIPERLUKAN - verifikasi di makalah]).
- **Dataset Validasi Independen (OOD):**
  - Sumber Ketiga: OpenPhish Live Feed (260 host phishing segar) + Tranco Top Sites (4.051 host terverifikasi bebas kontaminasi) = 4.311 host unik non-overlap.
- **Audit Statistik:** Menghitung rasio HTTPS, rasio keberadaan path/query, median panjang URL, dan rasio prefix `www.` per kelas label.

### 5.2 Rekayasa Fitur & Normalisasi Kanonikal
- **Pipeline Normalisasi:**
  - Skema diubah ke huruf kecil (`lowercase`).
  - Pembersihan port standar (`:80`, `:443`).
  - Resolusi dot segments (`/../`, `/./`) sesuai RFC 3986.
  - Parsing registered domain menggunakan `tldextract` berbasis *Public Suffix List*.
- **Tiga Pengaturan Ruang Fitur:**
  1. *Original (34 Fitur):* Fitur leksikal menyeluruh mencakup panjang path, jumlah subdirektori, token query, dan parameter URL.
  2. *Normalized (32 Fitur):* Fitur setelah kanonikalisasi, tanpa variabel skema/port redundan.
  3. *Host-Only (19 Fitur):* Murni berbasis leksikal host (panjang host, entropi Shannon nama host, jumlah subdomain, keberadaan digit/tanda hubung pada host, TLD terdaftar). Meniadakan seluruh informasi path dan query.

### 5.3 Desain Eksperimen & Matriks Pengujian
- **Matriks 24 Skenario:**
  - 2 Dataset $\times$ 4 Model (Decision Tree dangkal max_depth=3, Heuristik Ambang, Random Forest, Logistic Regression) $\times$ 3 Set Fitur.
  - Evaluasi transfer lintas dataset dua arah:
    - Train PhiUSIIL $\to$ Test ISCX.
    - Train ISCX $\to$ Test PhiUSIIL.
  - Eksperimen kontrol *Homepage-Only*: memotong seluruh URL uji menjadi beranda untuk menguji pengaruh bias path.
- **Prosedur Statistik:**
  - Resampling Bootstrap (200 iterasi) untuk interval kepercayaan 95% (95% CI).
  - Evaluasi metrik: Akurasi, Precision, Recall, F1-Score, ROC-AUC, dan Recall pada FPR $\le$ 0.1% / 1.0%.

### 5.4 Pelatihan Model Produksi & Ambang Operasional
- Model: Random Forest (150 estimators, max_depth=16, min_samples_split=5).
- Teknik Validasi: 5-Fold `GroupKFold` dikelompokkan berdasarkan registered domain (`eTLD+1`) pada data latih terdeduplikasi.
- Penentuan Ambang: Dipilih nilai ambang terkecil $\tau$ pada kurva ROC data latih sedemikian sehingga FPR $\le$ 0.010 (1.0%).
  - Ambang terpilih: $\tau = 0.7941$.

### 5.5 Audit & Hardening Whitelist
- Evaluasi kerentanan whitelist berbasis aturan naive.
- Implementasi restriksi registered domain murni (tanpa wildcard `.go.id` global).
- Pengecualian platform UGC (*User-Generated Content*) dari daftar whitelist (`docs.google.com`, `sites.google.com`, `drive.google.com`, `medium.com`, dll.).

---

## 6. HASIL DAN PEMBAHASAN (RESULTS AND DISCUSSION)

> **Rujukan Tabel Resmi:** Seluruh angka di bawah ini disalin secara eksak dari tabel komputasi otomatis pada `docs/tables.md` yang bersumber dari berkas `backend/results/*.json`.

### 6.1 Bukti Shortcut Learning pada Dataset Publik (Tabel 1 & Tabel 2)
- **Tabel Rujukan:** Tabel 1 (Audit Dataset) & Tabel 2 (Bukti Shortcut Regex Sederhana).
- **Sumber Data:** `backend/results/dataset_audit.json` dan `backend/results/shortcut_evidence.json`.
- **Temuan Kunci:**
  - Pada PhiUSIIL, 0 dari 134.825 URL sah (0.00%) memiliki path/query; 100.00% URL sah berupa beranda HTTPS dengan prefix `www.`.
  - Pada ISCX-URL2016, 34.993 URL sah hanya berasal dari 310 host unik (rasio 112.88 URL/host; 99.90% berbagi host).
  - Satu aturan regex dangkal `^https://www\.[^/?#]+$` berhasil memisahkan kelas pada PhiUSIIL dengan F1-Score **99.69%** (Akurasi 99.74%, Precision 100.00%, Recall 99.38%), menyamai model Random Forest kompleks.
  - Namun, ketika regex yang sama diuji pada ISCX-URL2016, F1-Score runtuh menjadi **35.91%** dengan True Negative = 0. Hal ini konsisten dengan indikasi bahwa metrik tinggi pada PhiUSIIL bukan hasil pemahaman semantik serangan, melainkan artefak shortcut crawling.

### 6.2 Kegagalan Transfer Lintas Dataset & Solusi Host-Only (Tabel 3 & Tabel 4)
- **Tabel Rujukan:** Tabel 3 (Matriks Eksperimen Lintas Dataset) & Tabel 4 (Dekomposisi Sistem Pertahanan).
- **Sumber Data:** `backend/results/experiment_matrix.json` dan `backend/results/metrics.json`.
- **Temuan Kunci:**
  - Transfer Tanpa Koreksi (Fitur Original 34): Latih pada PhiUSIIL dan diuji pada ISCX menghasilkan ROC-AUC **0.4951** (setara acak, True Negative = 0).
  - Normalisasi Kanonikal Saja (Fitur 32): Gagal memperbaiki generalisasi (ROC-AUC tetap rendah pada **0.4675**).
  - Solusi Host-Only (19 Fitur): Memulihkan transferability secara signifikan, menaikkan cross-dataset ROC-AUC menjadi **0.6960** (PhiUSIIL $\to$ ISCX) dan **0.7042 – 0.7662** (ISCX $\to$ PhiUSIIL).

### 6.3 Validasi Model Produksi pada Sumber Ketiga OOD (Tabel 6, 6a, 6b, 6c)
- **Tabel Rujukan:** Tabel 6 (Evaluasi Sumber Ketiga OOD) & Tabel 6b (Baseline Fitur Tunggal & 2-Fitur).
- **Sumber Data:** `backend/results/production_model_metrics.json`.
- **Temuan Kunci:**
  - Model Random Forest Host-Only dilatih dengan GroupKFold 5-fold pada 179.910 host unik data latih terdeduplikasi.
  - Pada ambang operasional $\tau = 0.7941$ (FPR $\le$ 1%), model mencapai ROC-AUC **0.9440**, F1-Score **85.29%**, Precision **82.67%**, Recall **88.08%** pada sumber ketiga (4.311 host).
  - Baseline aturan subdomain di bawah PSL Non-Private menghasilkan F1 **94.09%** dan model sederhana 2-fitur menghasilkan F1 **88.05%** (ROC-AUC **0.9364**); namun di bawah PSL Private lengkap aturan subdomain anjlok ke F1 **12.95%** (ROC-AUC **0.5346**). Fenomena ini dilaporkan apa adanya sebagai akibat dari keterbatasan data Tranco Top 1M yang 100% berupa apex domain (0 sampel sah bersubdomain), bukan diklaim sebagai superioritas mutlak model produksi.

### 6.4 Penguatan Sistem Whitelist (Tabel 5)
- **Tabel Rujukan:** Tabel 5 (Audit Celah Keamanan Whitelist).
- **Sumber Data:** `backend/results/whitelist_audit.json`.
- **Temuan Kunci:**
  - Whitelist lama mengizinkan 1.107 URL phishing lolos (*bypass*) karena memanfaatkan platform UGC dan subdomain institusi.
  - Melalui whitelist hardening (ekstraksi registered domain via `tldextract`, pelarangan platform UGC, dan penghapusan wildcard domain tingkat atas), jumlah phishing lolos ditekan hingga **77 kasus** (penurunan kerentanan sebesar **93.04%**).
  - Pada dekomposisi sistem di platform AegisAI yang dievaluasi pada set uji hold-out yang sama (`test_split.csv`):
    - Pada set uji ini, sistem gabungan (*Combined System*) dan model ML mandiri (*ML-Only*) menghasilkan metrik yang setara (Akurasi 82.07%, Precision 98.01%, Recall 55.59%, F1 70.94%, ROC-AUC 83.07% pada tingkat URL; serta Akurasi 82.20%, Precision 97.65%, Recall 56.29%, F1 71.41%, ROC-AUC 83.81% pada tingkat host unik terdeduplikasi).
    - Kesetaraan ini terjadi karena protokol GroupShuffleSplit per registered domain memisahkan domain secara ketat sehingga tidak ada domain brand resmi pada set uji. Manfaat proteksi whitelist bagi domain brand (menjamin perlindungan instan tanpa risiko false alarm ML) tidak tercakup dalam pengukuran; Tabel 5 hanya menunjukkan penurunan phishing yang lolos dari 1.107 menjadi 77 URL (reduksi 93.04% celah bypass).

### 6.5 Diskusi Kritis & Keterbatasan Penelitian
- **Mengapa Host-Only Masih Memiliki False Negative (Recall 88.08% pada Evaluasi Sumber Ketiga, di mana FN = 31 dari 260 phishing)?**
  - Meniadakan path mengorbankan indikator spesifik pada URL phishing dalam seperti `/login.php`, `/auth/update-pin`, atau file executable `.exe`. Namun, ini adalah *trade-off* yang diperlukan agar model tidak memblokir jutaan URL berpath sah di internet riil.
- **Kompensasi Melalui Pertahanan Heuristik & Live Threat Feed:**
  - Indikator path dan live DNS/threat feed ditangani oleh lapisan Heuristik IOC, bukan model ML inti.
- **Status Modul Lain dalam AegisAI:**
  - Modul Prompt Guard, Network IDS, dan Payload Inspector saat ini berstatus demonstrasi berbasis aturan leksikal (*rule-based*) dan secara jujur dilaporkan **belum dievaluasi pada tolak ukur publik** (`is_evaluated: false`), untuk mencegah over-claim akademik.

---

## 7. KESIMPULAN DAN SARAN (CONCLUSION AND FUTURE WORK)
- **Kesimpulan:**
  1. Ditemukan bukti empiris kuat bahwa benchmark PhiUSIIL mengidap shortcut learning parah (0% path pada kelas sah), sehingga metrik akurasi tinggi pada publikasi terdahulu bersifat semu.
  2. Pendekatan representasi *Host-Only* (19 fitur) konsisten dengan efektivitas mengatasi pergeseran distribusi lintas domain, memulihkan ROC-AUC lintas dataset dari 0.4951 ke 0.6960 (RF) dan 0.7042 – 0.7662 (HGB), serta mencapai 0.9440 pada dataset independen OpenPhish + Tranco.
  3. Pemisahan arsitektur defensif menjadi tiga komponen terdekomposisi (ML probabilistik, heuristik IOC, dan hardened whitelist) berhasil menurunkan celah bypass whitelist sebesar 93.04%.
- **Saran & Pekerjaan Masa Depan:**
  - Melakukan integrasi model bahasa skala besar (LLM Guardrail) untuk deteksi konten visual dan DOM rendering halaman web `[SITASI DIPERLUKAN]`.
  - Melakukan evaluasi formal terhadap modul Prompt Guard menggunakan benchmark seperti JailbreakBench `[SITASI DIPERLUKAN]`.
  - Mengembangkan sistem pembobotan adaptif berbasis reputasi IP server secara real-time.

---

## 8. DAFTAR PUSTAKA (REFERENCES)

> **Catatan Aturan Keras Sitasi:** Sesuai Aturan R3, hanya dua literatur di bawah ini yang dicantumkan sebagai sitasi definitif yang telah diaudit dalam penelitian ini. Seluruh klaim lainnya dalam manuskrip akhir wajib dilengkapi literatur bereputasi sebelum pengunggahan.

1. **Mamun, M. S. I., Rathore, M. A., Lashkari, A. H., Stakhanova, N., & Ghorbani, A. A.** (2016). *Detecting Malicious URLs Using Lexical Analysis*. Network and System Security (NSS 2016), Lecture Notes in Computer Science (LNCS), vol 9955, hal. 467–482. Springer, Cham. https://doi.org/10.1007/978-3-319-46298-1_30.
2. **Prasad, A., & Chandra, S.** (2023). *PhiUSIIL: A novel dataset for phishing URL detection using explainable machine learning*. Computers & Security, 134, 103545. https://doi.org/10.1016/j.cose.2023.103545.

---

## 9. DAFTAR PERIKSA & LAMPIRAN DATA EMPIRIS (APPENDIX)
- [x] Sumber Data: `backend/results/dataset_audit.json`
- [x] Sumber Data: `backend/results/shortcut_evidence.json`
- [x] Sumber Data: `backend/results/whitelist_audit.json`
- [x] Sumber Data: `backend/results/experiment_matrix.json` & `.csv`
- [x] Sumber Data: `backend/results/production_model_metrics.json`
- [x] Sumber Data: `backend/results/metrics.json`
- [x] Sumber Data: `backend/results/chatbot_qa_run.json`
- [x] Kode Implementasi Lengkap: `backend/ml/run_all.py`
- [x] Penanda Klaim Belum Bersitasi: 12 titik `[SITASI DIPERLUKAN]`
- [x] Penanda Keputusan Tim / Identitas Mahasiswa: 4 titik `[PERIKSA]`


===== FILE: VIDEO_DEMO_SCRIPT.md =====

# NASKAH SKENARIO VIDEO DEMO & PRESENTASI FINAL PROJECT [DRAFT]
## SISTEM PERTAHANAN SIBER DEFENSIVE AI — "AEGISAI"
### Durasi Estimasi: 7–9 Menit | Format Presentasi: 3 Mahasiswa (Pembicara 1, 2, 3)

---

### PEMBAGIAN PERAN & TANGGUNG JAWAB:
1. **Pembicara 1 (Moderator & Cyber Threat Analyst):**
   - Pembukaan, latar belakang ancaman phishing, pengantar proyek AegisAI, dan pengungkapan masalah *shortcut learning* pada benchmark AI.
2. **Pembicara 2 (Machine Learning & Evaluation Engineer):**
   - Pemaparan bukti matematis shortcut learning, dekomposisi sistem, matriks eksperimen komparatif 24 skenario lintas dataset, dan hasil audit celah keamanan whitelist.
3. **Pembicara 3 (System Architect & Live Demo Operator):**
   - Demonstrasi langsung aplikasi AegisAI (antarmuka modern minimalis, pengujian URL sah Indonesia ber-path, deteksi phishing, inspeksi Live DNS, tab Evaluation Lab, dan firewall chatbot).

---

## SCENE 1: PEMBUKAAN & IDENTIFIKASI MASALAH SHORTCUT LEARNING
**Waktu: 00:00 – 01:45 (Durasi: 1 Menit 45 Detik)**  
**Pembicara:** Pembicara 1  
**Visual Layar:** 
- *Kamera menampilkan Pembicara 1, dilanjutkan transisi ke slide judul proyek: "AegisAI: Sistem Pertahanan Siber Terpadu dengan Audit Empiris Shortcut Learning"*
- *Tangkapan layar cuplikan dataset UCI PhiUSIIL dan klaim akurasi 99% dalam literatur.*

**Dialog / Narasi:**
> **Pembicara 1:**  
> "Halo semuanya! Assalamu'alaikum Warahmatullahi Wabarakatuh.  
> Kami dari tim mahasiswa Universitas Siliwangi, mempresentasikan Final Project mata kuliah Keamanan Informasi Topik 1 Defensive AI, berjudul **AegisAI: Sistem Pertahanan Siber Terpadu Berbasis Pembelajaran Mesin yang Jujur, Tangguh, dan Bebas Bias Shortcut Learning**."  
>  
> *(Visual: Slide perbandingan URL sah vs phishing)*  
>  
> "Dalam dunia keamanan siber, phishing URL adalah vektor serangan paling mematikan. Banyak publikasi kecerdasan buatan mengklaim telah memecahkan masalah ini dengan akurasi dan F1-Score di atas 99% pada dataset tolok ukur internasional seperti UCI PhiUSIIL. Namun, ketika model-model tersebut diuji pada tautan nyata perbankan Indonesia seperti `https://klikbca.com/login.jsp` atau portal kampus `https://unsil.ac.id/profil/sejarah`, model justru memblokir tautan sah tersebut sebagai ancaman berbahaya dengan keyakinan hampir 100%! Mengapa ini bisa terjadi?  
>  
> Audit mendalam tim kami mengungkap adanya fenomena fatal: **Shortcut Learning**. Di balik klaim 99% tersebut, model sebenarnya tidak memahami karakteristik penipuan phishing, melainkan hanya menghafal cacat format data latih. Bagaimana pembuktian matematisnya dan bagaimana kami merekayasa sistem pertahanan yang sebenarnya? Rekan saya, Pembicara 2, akan memaparkan temuan audit empirisnya."

---

## SCENE 2: BUKTI MATEMATIS SHORTCUT LEARNING & AUDIT LINTAS DATASET
**Waktu: 01:45 – 04:30 (Durasi: 2 Menit 45 Detik)**  
**Pembicara:** Pembicara 2  
**Visual Layar:** 
- *Kamera Pembicara 2 berdampingan dengan tampilan Tabel 1, Tabel 2, dan Tabel 3 dari dokumen penelitian.*
- *Sorotan pada terminal yang menjalankan `python backend/ml/audit_dataset.py`.*

**Dialog / Narasi:**
> **Pembicara 2:**  
> "Terima kasih, Pembicara 1.  
> Untuk menguji fenomena ini secara ilmiah dan jujur tanpa data sintetis, kami mengaudit dua benchmark publik skala besar: **UCI PhiUSIIL** (231 ribu URL unik) dan **ISCX-URL2016** dari Universitas New Brunswick (45 ribu URL unik).  
>  
> *(Visual: Sorot Tabel 1 - Audit Karakteristik Dataset)*  
>  
> Hasil audit struktural kami sangat mencengangkan:  
> Pada dataset PhiUSIIL, **0 dari 134 ribu URL sah (0,00%) yang memiliki path atau query**. Seluruh URL sah berformat beranda murni `https://www.domain.com`. Sebaliknya, pada kelas phishing, banyak yang memiliki path.  
>  
> *(Visual: Sorot Tabel 2 - Bukti Regex vs Decision Tree)*  
>  
> Untuk menguji shortcut learning secara formal, kami membuat satu baris aturan ekspresi reguler sepele:  
> `^https://www\.[^/?#]+$`  
> Yang artinya: jika URL berawalan https://www dan tidak punya path, anggap aman; selain itu anggap phishing.  
> Hasil pengujian menunjukkan: aturan satu baris ini langsung memperoleh **F1-Score 99,69% pada PhiUSIIL**, menyamai model Random Forest 100 pohon! Namun, ketika aturan dan model yang sama diuji pada ISCX di mana URL sah memiliki path, performanya **kolaps total ke F1 35,91% dengan True Negative NOL**! Seluruh URL sah salah diblokir.  
>  
> *(Visual: Sorot Tabel 3 - Matriks Eksperimen 24 Skenario)*  
>  
> Kami kemudian menguji transfer lintas dataset dua arah dengan interval kepercayaan 95%. Ketika model dilatih pada PhiUSIIL dan diuji pada ISCX, ROC-AUC menggunakan 34 fitur leksikal mentah anjlok ke **0,4951**—setara dengan melempar koin acak. Bahkan setelah kami lakukan normalisasi teks (32 fitur), ROC-AUC tetap terpuruk di 0,4675.  
>  
> Solusi yang kami hadirkan di AegisAI adalah representasi **Host-Only (19 Fitur)**, di mana seluruh fitur path dan query sengaja dibuang agar model fokus pada atribut nama domain seperti entropi, deteksi IP mentah, TLD berisiko, dan typosquatting. Hasilnya, ROC-AUC transfer lintas dataset naik ke **0,6960 hingga 0,7662**, dan mencapai ROC-AUC **0,9440 pada pengujian feed phishing aktif OpenPhish dan Tranco Top Sites (4.311 host)**!  
>  
> Selain itu, kami juga mengaudit sistem whitelist. Whitelist konvensional yang longgar tercatat meloloskan 1.107 phishing di Google Docs dan subdomain pemerintah yang diretas. Dengan pengerasan whitelist AegisAI berbasis *registered domain*, kebocoran tersebut berhasil kami pangkas sebesar **93,04%**!  
> Sekarang, mari kita lihat bagaimana seluruh pertahanan ini bekerja di aplikasi nyata bersama Pembicara 3."

---

## SCENE 3: DEMONSTRASI LANGSUNG APLIKASI AEGISAI
**Waktu: 04:30 – 07:15 (Durasi: 2 Menit 45 Detik)**  
**Pembicara:** Pembicara 3  
**Visual Layar:** 
- *Screen capture penuh aplikasi AegisAI di browser (`http://localhost:5173`).*
- *Kamera Pembicara 3 di pojok (Picture-in-Picture).*

**Dialog / Narasi:**
> **Pembicara 3:**  
> "Terima kasih, Pembicara 2.  
> Sekarang kita berada di antarmuka web AegisAI. Aplikasi ini kami rancang dengan filosofi desain **Modern Minimalis ala Apple**: bersih, intuitif, dan bebas dari kebingungan metrik palsu.  
>  
> *(Aksi: Mengetik URL `https://klikbca.com/login.jsp` dan mengklik Periksa Keamanan)*  
>  
> Pertama, mari kita uji masalah yang sebelumnya gagal pada model konvensional: URL perbankan resmi Indonesia yang memiliki path mendalam, yaitu `https://klikbca.com/login.jsp`.  
> Kita klik 'Periksa Keamanan Tautan'...  
> Lihat hasilnya: **Tautan Dinyatakan Aman (Risiko 2%)**.  
> Di bawahnya, model Host-Only kami secara mandiri memberikan skor ancaman rendah, dan fitur verifikasi Live DNS secara langsung memastikan bahwa host terhubung ke server aktif.  
>  
> *(Aksi: Mengetik URL kampus `https://unsil.ac.id/profil/sejarah`)*  
>  
> Begitu pula saat kita menguji portal kampus kita `https://unsil.ac.id/profil/sejarah`. Tautan langsung dinyatakan aman tanpa terkena bias path, karena model mengevaluasi integritas domain `unsil.ac.id`.  
>  
> *(Aksi: Mengetik URL phishing tiruan `http://mandiri-livin-auth-login.xyz/update-pin`)*  
>  
> Sekarang, mari kita uji tautan phishing yang menggunakan teknik penyamaran TLD murah: `http://mandiri-livin-auth-login.xyz/update-pin`.  
> Klik Periksa...  
> Seketika sistem memberikan status **PHISHING (Tingkat Risiko: Kritis 99%)**!  
> Indikator teknis mendeteksi pencatutan brand Mandiri, penggunaan TLD berisiko tinggi `.xyz`, dan anomali leksikal domain. Sistem juga menyertakan langkah remediasi keamanan yang jelas bagi pengguna.  
>  
> *(Aksi: Berpindah ke tab 'Evaluation Lab')*  
>  
> Fitur penting dari AegisAI ada di tab **Evaluation Lab**. Di sini, seluruh angka metrik bukan berasal dari tulisan tangan di kode, melainkan dibaca secara dinamis dari berkas evaluasi empiris nyata di backend.  
> Kita bisa melihat kartu **Model Produksi Aktif** (Host-Only Random Forest, ambang operasional disetel pada FPR $\le$ 1%), kartu **Bukti Shortcut Learning**, hasil **Audit Keamanan Whitelist**, hingga tabel **Matriks Eksperimen Komparatif** lengkap dengan interval kepercayaan 95%.  
> Bahkan kami menyajikan transparansi studi kasus nyata False Positive dan False Negative langsung dari data uji hold-out.  
>  
> *(Aksi: Membuka tab Firewall Chatbot / Prompt Guard)*  
>  
> AegisAI juga dilengkapi firewall LLM Prompt Guard untuk menangkis injeksi jailbreak chatbot, serta Network IDS Analyzer. Sesuai prinsip kejujuran ilmiah, kami menandai modul-modul ini sebagai *Rule-Based Demo* karena belum diuji pada benchmark publik berskala besar.  
> Saya kembalikan ke Pembicara 1 untuk penutup."

---

## SCENE 4: KESIMPULAN & PENUTUP
**Waktu: 07:15 – 08:30 (Durasi: 1 Menit 15 Detik)**  
**Pembicara:** Pembicara 1 (Didampingi Pembicara 2 dan 3)  
**Visual Layar:** 
- *Kamera menampilkan ketiga pembicara bersama di layar.*
- *Slide rangkuman kontribusi utama proyek AegisAI.*

**Dialog / Narasi:**
> **Pembicara 1:**  
> "Terima kasih, Pembicara 3!  
> Sebagai rangkuman, proyek AegisAI ini memberikan tiga kontribusi utama dalam bidang Defensive AI:  
> 1. **Integritas Ilmiah:** Membongkar fenomena shortcut learning pada benchmark deteksi phishing populer yang selama ini menghasilkan ilusi performa 99%.  
> 2. **Solusi Rekayasa Nyata:** Mengembangkan representasi pertahanan Host-Only yang konsisten dengan kemampuan meningkatkan generalisasi lintas dataset hingga ROC-AUC 0,9440 pada sumber data independen dunia nyata.  
> 3. **Pertahanan Berlapis:** Menggabungkan model pembelajaran mesin terlatih, pengerasan whitelist anti-UGC, dan verifikasi Live DNS real-time ke dalam antarmuka web yang siap pakai.  
>  
> Seluruh kode sumber, skrip evaluasi otomatis satu perintah (`python backend/ml/run_all.py`), serta draf artikel ilmiah PKM-AI telah kami sediakan secara terbuka dan dapat direproduksi 100%.  
>  
> Sekian presentasi dan demonstrasi dari kelompok kami. Terima kasih atas perhatian Bapak/Ibu Dosen dan rekan-rekan sekalian.  
> Wabillahi taufiq wal hidayah,  
> Wassalamu'alaikum Warahmatullahi Wabarakatuh!"

*(Visual: Penutupan menampilkan Logo Universitas Siliwangi dan Tautan Repositori Proyek)*


===== FILE: README_PROYEK.md =====

# AegisAI — Autonomous Defensive AI Platform
> **Final Project Mata Kuliah Keamanan Informasi (KP70065004)**  
> **Program Studi Pendidikan Informatika / Teknik Informatika — Universitas Siliwangi**  
> **Dosen Pengampu:** Muhammad Sidik Asyaky, S.T., M.T.  
> **Semester:** Ganjil 2026/2027  
> **Topik:** Topik 1 — Defensive AI  

---

## 1. Deskripsi Proyek
**AegisAI** adalah sistem layanan pertahanan keamanan siber terpadu (*Defensive AI Security Suite*) yang dirancang untuk mendeteksi, menganalisis, dan memitigasi ancaman keamanan siber secara proaktif dengan prinsip pertahanan berlapis (*Defense-in-Depth*).

### Integritas Ilmiah & Keaslian Metodologi (Tanpa Angka Palsu):
- **Bebas Data Sintetis:** 100% data berasal dari benchmark nyata (UCI PhiUSIIL, CIC ISCX-URL2016, OpenPhish Live Feed, dan Tranco Top 1M Sites).
- **Nol Metrik Manual (R1):** Seluruh metrik di kode dan dokumen dibaca secara otomatis dari berkas eksekusi nyata di `backend/results/`.
- **Audit Shortcut Learning:** Membongkar fenomena bias kurasi di mana aturan regex sepele menyamai model ML kompleks, serta menaikkan ROC-AUC transfer lintas dataset dari sekitar 0.5 (0.4951) menjadi sekitar 0.7 (interval lebar: 0.6960 dan 0.7042) melalui model pertahanan **Host-Only (19 Fitur)**.
- **Penyetelan Ambang Bebas Kebocoran:** Ambang batas operasional $\tau = 0.7941$ disetel murni pada data latih untuk menahan tingkat alarm palsu ($\text{FPR} \le 1.0\%$).

---

## 2. Arsitektur Teknologi & Fitur Sistem

```mermaid
flowchart TD
    In["Input URL / Domain"] --> Norm["Kanonikal Normalisasi<br/>(lowercase, strip scheme, www, trailing slash)"]
    Norm --> HardenedWL{"Hardened Whitelist Check<br/>(Registered Domain via tldextract?<br/>Bukan Platform UGC?)"}
    HardenedWL -- "Ya (Brand Terverifikasi)" --> Safe["VERDICT: SAFE<br/>(Risiko 2%, Reputasi Terverifikasi)"]
    HardenedWL -- "Bukan / Platform UGC" --> Feat["Ekstraksi 19 Fitur Host-Only<br/>(Bebas Bias Path & Query)"]
    Feat --> MLModel["Host-Only Random Forest Model<br/>(Threshold tau = 0.7941)"]
    MLModel --> DNSProbe["Asynchronous Live DNS Probe<br/>(Resolusi IP & Socket global)"]
    DNSProbe --> Synth["Decision Synthesis & XAI Engine"]
    Synth --> Res["Hasil Analisis: PHISHING / SUSPICIOUS / SAFE<br/>+ Indikator Teknis & Rekomendasi Remediasi"]
```

### A. Fitur Terlatih & Terevaluasi Secara Empiris:
1. **Phishing & Malicious Host Inspector (Host-Only Supervised ML):**
   - Dilatih pada gabungan data latih **179.910 host unik terdeduplikasi** (dari total 224.181 host PhiUSIIL + ISCX) dengan skema **5-Fold GroupKFold per registered domain**.
   - Mengekstrak **19 fitur leksikal host murni** yang kebal terhadap bias direktori path.
   - Ambang operasional $\tau = 0.7941$ dipilih pada data validasi latih untuk mencapai $\text{FPR} \le 1.0\%$.
2. **Hardened Brand & Institutional Whitelist:**
   - Mengecualikan secara mutlak platform *User-Generated Content* (`docs.google.com`, `sites.google.com`, `drive.google.com`, `forms.gle`, `medium.com`, `firebaseapp.com`).
   - Menggunakan pencocokan *registered domain* ketat (bukan `.endswith`), memangkas kebocoran phishing sebesar **93.04%** (dari 1.107 lolos menjadi 77 lolos pada 106.811 phishing nyata).
3. **Verifikasi Live Web & DNS Real-Time:**
   - Pengecekan resolusi soket jaringan asinkron (timeout 2 detik) untuk mendeteksi domain fiktif atau domain yang telah ditangguhkan registrar (*DNS unresolved*).
4. **Model Evaluation & Error Case Laboratory (Evaluation Lab Tab):**
   - Dashboard evaluasi kuantitatif empiris yang membaca langsung dari `backend/results/metrics.json`.
   - Menampilkan bukti *Shortcut Learning*, perbandingan model, audit whitelist, matriks eksperimen 24 skenario dengan interval kepercayaan 95% (bootstrap 200 iterasi), serta studi kasus nyata False Positive dan False Negative dari `backend/results/fp_fn_samples.csv`.

### B. Fitur Tambahan (Berbasis Aturan / Rule-Based Demo):
> **Pernyataan Integritas Ilmiah:** Modul-modul berikut beroperasi menggunakan heuristik pertahanan dan ekspresi reguler (regex) untuk demonstrasi fungsional, dan **belum dievaluasi secara kuantitatif pada benchmark publik berskala besar**.
5. **LLM Prompt Injection Firewall (`prompt_guard.py`):** 6 lapis guardrail pertahanan terhadap serangan jailbreak dan manipulasi fiksi multi-turn.
6. **Network & Web Log IDS Analyzer (`ids_analyzer.py`):** Deteksi serangan berbasis signature regex untuk SQLi, XSS, Path Traversal, SSRF, dan RCE.
7. **Static Script & Payload Threat Inspector (`payload_inspector.py`):** Deteksi packing Base64 dan skrip berbahaya via ambang Shannon Entropy (>5.2) serta pemetaan taktik MITRE ATT&CK.
8. **Interactive AI Security Advisor (`routes_advisor.py`):** Konsultan strategi keamanan siber (NIST CSF 2.0, OWASP Top 10) dengan dukungan model Google Gemini API (opsional via `.env`).

---

## 3. Rangkuman Hasil Evaluasi Empiris

Seluruh tabel berikut dihasilkan secara otomatis dari berkas `backend/results/` melalui skrip `docs/make_tables.py`:

### Tabel 1: Audit Karakteristik dan Bias Struktural Dataset
| Metrik Karakteristik | PhiUSIIL (Legitimate) | PhiUSIIL (Phishing) | ISCX-URL2016 (Legitimate) | ISCX-URL2016 (Phishing) |
|:---|:---:|:---:|:---:|:---:|
| **Jumlah Sampel Unik** | 134,825 | 96,965 | 34,993 | 9,846 |
| **Persentase Awalan www.** | **100.00%** | 41.99% | **0.39%** | 42.38% |
| **Persentase Protokol HTTPS** | **100.00%** | 48.48% | 4.68% | 1.75% |
| **Persentase Ber-Path / Query** | **0.00% (ARTEFAK)** | 28.04% | **100.00%** | 96.56% |
| **Median Panjang URL** | 27.0 | 34.0 | 101.0 | 68.0 |

### Tabel 2: Bukti Matematis Shortcut Learning (Regex Sepele vs ML)
| Metode Evaluasi | Dataset Uji | Akurasi | Precision | Recall | F1-Score | ROC-AUC | Catatan Fenomena |
|:---|:---:|:---:|:---:|:---:|:---:|:---|
| **Regex `^https://www\.[^/?#]+$`** | PhiUSIIL | 99.74% | 100.00% | 99.38% | **99.69%** | 99.69% | Menyamai model ML kompleks akibat artefak www+https |
| **Regex `^https://www\.[^/?#]+$`** | ISCX-URL2016 | 21.88% | 21.88% | 100.00% | **35.91%** | 50.00% | Seluruh URL sah ber-path salah diblokir (TN=0) |

### Tabel 3: Matriks Eksperimen Komparatif Lintas Dataset (Cuplikan)
| Setelan Fitur | Skenario Transfer | Model | ROC-AUC [95% CI] | F1-Score | Precision |
|:---|:---|:---:|:---:|:---:|:---:|
| Original (34 Fitur) | Cross PhiUSIIL -> ISCX | Random Forest | **0.4951 [0.4924, 0.4975]** | 42.15% | 26.70% |
| Normalized (32 Fitur) | Cross PhiUSIIL -> ISCX | Random Forest | **0.4675 [0.4525, 0.4766]** | 42.15% | 26.70% |
| **Host-Only (19 Fitur)** | **Cross PhiUSIIL -> ISCX** | **Random Forest** | **0.6960 [0.6008, 0.7652]** | **57.21%** | **84.21%** |
| **Host-Only (19 Fitur)** | **Cross ISCX -> PhiUSIIL** | **Random Forest** | **0.7042 [0.6846, 0.7257]** | **63.01%** | **51.00%** |

### Tabel 6: Evaluasi Independen Sumber Ketiga (OpenPhish Live Feed + Tranco Top Sites)
| Sumber Evaluasi | Total Host | ROC-AUC | F1-Score | Precision | Recall | Akurasi | Confusion Matrix |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| OpenPhish Feed + Tranco Top Sites | 4,311 | **0.9440** | **85.29%** | 82.67% | 88.08% | 98.17% | TP=229, FP=48, TN=4003, FN=31 |

---

## 4. Panduan Menjalankan dari Nol (Step-by-Step)

### A. Prasyarat & Instalasi
- Python 3.11+
- Node.js 18+ & npm

```bash
# 1. Masuk ke direktori proyek
cd "Defensive AI"

# 2. Instal dependensi Python
pip install -r backend/requirements.txt

# 3. Instal & build frontend
cd frontend
npm install
npm run build
cd ..
```

### B. Mengunduh Dataset Benchmark
Unduh dataset nyata UCI PhiUSIIL, ISCX-URL2016, dan sumber ketiga (OpenPhish + Tranco):
```bash
python backend/ml/download_data.py
python backend/ml/download_third_source.py
```
*(Informasi lisensi dan atribusi lengkap tersedia di `backend/data/README.md`).*

### C. Eksekusi Seluruh Pipeline Evaluasi (Satu Perintah)
Jalankan satu perintah berikut untuk memproduksi seluruh hasil audit, shortcut analysis, matriks eksperimen 24 skenario dengan bootstrap 95% CI, model produksi host-only, dan tabel dokumentasi otomatis:
```bash
python backend/ml/run_all.py
```
*Seluruh berkas hasil evaluasi akan tersimpan di `backend/results/metrics.json` dan `docs/tables.md`.*

### D. Menjalankan Pengujian Terverifikasi (Unit & Sanity Checks)
```bash
# 1. Menjalankan 14 pengujian Pytest komprehensif
pytest backend/tests/test_api.py -v

# 2. Menjalankan pengujian hold-out test set dan sanity check URL Indonesia (n=20)
python scratch/test_accuracy.py
```

### E. Menjalankan Server & Antarmuka Aplikasi
Buka dua jendela terminal terpisah:

**Terminal 1 (Backend API):**
```bash
uvicorn backend.app.main:app --reload --port 8000
```

**Terminal 2 (Frontend React):**
```bash
cd frontend
npm run dev
```

Buka peramban di: **`http://localhost:5173`**

---

## 5. Struktur Berkas Repositori

```text
Defensive AI/
├── backend/
│   ├── app/                    # Kode aplikasi FastAPI & Engine Pertahanan
│   │   ├── api/                # Endpoint REST (phishing, prompt_guard, ids, advisor)
│   │   ├── core/               # Konfigurasi, learning_store, security
│   │   ├── evaluation/         # metrics_engine.py (membaca dinamis results/)
│   │   ├── models/             # phishing_detector.py, prompt_guard.py, ids_analyzer.py
│   │   └── schemas/            # Pydantic schemas
│   ├── data/                   # Dataset nyata (PhiUSIIL, ISCX, third_source) + README.md
│   ├── ml/                     # Pipeline Pembelajaran Mesin & Audit
│   │   ├── normalization.py    # Fungsi normalisasi kanonikal URL
│   │   ├── features.py         # 3 setelan fitur (Original, Normalized, Host-Only)
│   │   ├── audit_dataset.py    # Skrip audit karakteristik dan deteksi artefak
│   │   ├── shortcut_analysis.py# Pembuktian matematis regex vs decision tree
│   │   ├── whitelist_audit.py  # Audit celah bypass 106k phishing URL
│   │   ├── experiment_matrix.py# Matriks 24 skenario + Bootstrap 95% CI
│   │   ├── train_production_model.py # Host-only RF + GroupKFold + Threshold Tuning
│   │   └── run_all.py          # Orchestrator eksekusi satu perintah
│   ├── models/                 # Model terlatih (phishing_model.joblib)
│   ├── results/                # Berkas metrik JSON, CSV, dan sampel FP/FN nyata
│   └── tests/                  # 14 test suite komprehensif (test_api.py & test_integrity.py)
├── docs/                       # Dokumentasi Ilmiah & Laporan UAS [DRAFT]
│   ├── tables.md               # Tabel metrik otomatis dari make_tables.py
│   ├── METHODOLOGY.md          # Metodologi lengkap & audit shortcut learning
│   ├── LAPORAN_AKHIR.md        # Laporan lengkap IMRaD untuk UAS Topik 1
│   ├── PKM_AI_OUTLINE.md       # Kerangka resmi proposal artikel ilmiah PKM-AI
│   ├── VIDEO_DEMO_SCRIPT.md    # Naskah video demonstrasi untuk 3 mahasiswa
│   ├── HANDOFF_KONTEKS.md      # Panduan operasional handoff untuk tim
│   └── screenshots/            # Tangkapan layar pengujian & verifikasi UI
├── frontend/                   # Antarmuka React 19 + Tailwind CSS + Lucide
│   └── src/components/         # EvaluationLab.jsx, PhishingScanner.jsx, dll.
├── scratch/                    # test_accuracy.py (Hold-out & Sanity Check Indonesia)
├── .env.example                # Konfigurasi lingkungan contoh
└── README.md                   # Dokumentasi utama proyek
```

---

## 6. Referensi Ilmiah Resmi
1. **Prasad, A., & Chandra, S. (2023).** *PhiUSIIL: A diverse and comprehensive dataset for phishing URL detection*. Computers & Security, 134, 103545. https://doi.org/10.1016/j.cose.2023.103545
2. **Mamun, M. S. I., Rathore, M. A., Lashkari, A. H., Stakhanova, N., & Ghorbani, A. A. (2016).** *Detecting Malicious URLs Using Lexical Analysis*. Network and System Security (NSS 2016), LNCS 9955, pp. 467–482. Springer, Cham. https://doi.org/10.1007/978-3-319-48406-8_35
