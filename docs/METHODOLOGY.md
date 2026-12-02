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
