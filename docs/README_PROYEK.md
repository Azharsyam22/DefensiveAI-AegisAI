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
