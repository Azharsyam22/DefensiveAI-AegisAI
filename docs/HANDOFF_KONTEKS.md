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
- [x] Pengambilan 31 tangkapan layar resmi terverifikasi (`docs/screenshots/`).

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
├── screenshots/                           <- Katalog 31 tangkapan layar antarmuka pengguna resmi
│   └── SCREENSHOTS_INDEX.md               <- Indeks resolusi, tema, kondisi, dan deskripsi netral visual UI
├── grafik/                                <- Visualisasi kurva evaluasi model resmi (ROC, PR, Confusion Matrix)
└── dokumen_dosen/
    └── README_TAMBAHKAN.md                <- Folder penempatan silabus, rubrik nilai, dan template laporan dosen
```

---
*Dokumen ini disusun pada 22 November 2026 sebagai aset resmi serah terima proyek AegisAI.*
