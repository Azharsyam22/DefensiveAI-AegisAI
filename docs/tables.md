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
| **PSL Private Domains Included**<br/>*(Hosting gratis diakui suffix publik)* | Legitimate (Tranco)<br/>Phishing (OpenPhish)<br/>**Total** | 4,051<br/>242<br/>**4,293** | 0<br/>18<br/>**18** | 4,051<br/>260<br/>**4,311** | Di bawah PSL lengkap, domain seperti `foo.workers.dev` adalah registered domain. Phishing bersubdomain hanya 18 (6.92%). Aturan subdomain menghasilkan F1 rendah (12.95%). |
| **PSL Non-Private / ICANN-Only**<br/>*(Hosting gratis dianggap domain biasa)* | Legitimate (Tranco)<br/>Phishing (OpenPhish)<br/>**Total** | 4,051<br/>29<br/>**4,080** | 0<br/>231<br/>**231** | 4,051<br/>260<br/>**4,311** | Di bawah ICANN-only PSL, nama project dihitung sebagai subdomain. Phishing bersubdomain melonjak ke 231 (88.85%), memicu ilusi akurasi shortcut subdomain F1 94.09%. |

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
