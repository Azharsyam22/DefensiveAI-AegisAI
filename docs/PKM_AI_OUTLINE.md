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
