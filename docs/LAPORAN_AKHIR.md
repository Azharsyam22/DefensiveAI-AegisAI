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
   - 260 host phishing aktif yang disaring dari OpenPhish Community Feed.
   - 4.051 domain sah yang disaring dari daftar Tranco Top 1M Sites (setelah mengeksklusi host yang registered domain-nya overlap dengan data latih).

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
| **PSL Private Domains Included**<br/>*(Hosting gratis diakui suffix publik)* | Legitimate (Tranco)<br/>Phishing (OpenPhish)<br/>**Total** | 4,051<br/>242<br/>**4,293** | 0<br/>18<br/>**18** | 4,051<br/>260<br/>**4,311** | Di bawah PSL lengkap, domain seperti `foo.workers.dev` adalah registered domain. Phishing bersubdomain hanya 18 (6.92%). Aturan subdomain menghasilkan F1 rendah (12.95%). |
| **PSL Non-Private / ICANN-Only**<br/>*(Hosting gratis dianggap domain biasa)* | Legitimate (Tranco)<br/>Phishing (OpenPhish)<br/>**Total** | 4,051<br/>29<br/>**4,080** | 0<br/>231<br/>**231** | 4,051<br/>260<br/>**4,311** | Di bawah ICANN-only PSL, nama project dihitung sebagai subdomain. Phishing bersubdomain melonjak ke 231 (88.85%), memicu ilusi akurasi shortcut subdomain F1 94.09%. |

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
2. Evaluasi sumber ketiga memiliki keterbatasan representasi di mana dataset Tranco Top 1M 100% berupa apex domain (0 legit bersubdomain), menyebabkan baseline fitur tunggal `subdomain_count` (ICANN-only) mencapai F1 artifisial 94.09%.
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
