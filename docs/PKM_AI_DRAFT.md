# DRAF ARTIKEL ILMIAH PROGRAM KREATIVITAS MAHASISWA (PKM-AI)

> **Status Dokumen:** Draf Naskah Utuh Siap Sunting & Lengkapi Identitas (`[PERIKSA]` dan `[SITASI DIPERLUKAN]`)  
> **Skema:** PKM-AI (Program Kreativitas Mahasiswa — Artikel Ilmiah, Direktorat Pembelajaran dan Kemahasiswaan Kemdikbudristek)  
> **Keterkaitan Proyek:** Luaran Final Project Mata Kuliah Keamanan Informasi (KP70065004) — Topik 1 (Defensive AI)  
> **Integritas Data:** Seluruh angka numerik pada naskah ini disalin persis dari keluaran empiris `docs/tables.md` dan `backend/results/` tanpa angka rekaan.

---

# Mitigasi Kerentanan *Shortcut Learning* pada Deteksi *Phishing* Berbasis Pembelajaran Mesin melalui Representasi *Host-Only* dan *Hardening* Daftar Tepercaya

**Penulis:**  
1. `[PERIKSA: Nama Mahasiswa 1 / NIM]` — Program Studi Informatika, Fakultas Teknik, Universitas Siliwangi  
2. `[PERIKSA: Nama Mahasiswa 2 / NIM]` — Program Studi Informatika, Fakultas Teknik, Universitas Siliwangi  
3. `[PERIKSA: Nama Mahasiswa 3 / NIM]` — Program Studi Informatika, Fakultas Teknik, Universitas Siliwangi  

**Dosen Pendamping:**  
`[PERIKSA: Muhammad Sidik Asyaky, S.T., M.T. / NIDN]` — Program Studi Informatika, Fakultas Teknik, Universitas Siliwangi  

---

## ABSTRAK

Sistem deteksi *phishing* berbasis *Uniform Resource Locator* (URL) dengan algoritma pembelajaran mesin (*Machine Learning*) kerap dilaporkan mencapai performa di atas 99% pada dataset tolok ukur publik, namun sering mengalami penurunan performa ketika diuji di luar distribusi data latih (*out-of-distribution*). Penelitian ini melakukan audit empiris terhadap fenomena *shortcut learning* pada dua dataset publik, yakni UCI PhiUSIIL (231.790 URL unik) dan ISCX-URL2016 (44.839 URL unik). Hasil audit menunjukkan bahwa pada PhiUSIIL, 100,00% URL sah (134.825 sampel) tidak memiliki komponen *path* maupun *query* (0,00% ber-*path*) serta seluruhnya berformat `https://www.<host>`, sedangkan pada ISCX-URL2016 seluruh URL sah ber-*path* (100,00%) dengan redundansi host tinggi (34.993 URL berasal dari 310 host unik; rasio 112,88 URL/host). Akibat artefak ini, aturan ekspresi reguler sederhana `^https://www\.[^/?#]+$` mencapai F1-Score 99,69% pada PhiUSIIL, namun kolaps menjadi 35,91% dengan *True Negative* = 0 pada ISCX-URL2016. Pengujian transfer lintas dataset dua arah menggunakan 34 fitur leksikal mentah (Random Forest) hanya menghasilkan ROC-AUC 0,4951 (PhiUSIIL $\to$ ISCX), dan normalisasi kanonikal 32 fitur belum memulihkan transferabilitas (ROC-AUC 0,4675). Sebagai solusi, dirancang representasi *Host-Only* (19 fitur leksikal host murni) disertai validasi silang *GroupKFold* berbasis *registered domain* (*zero domain leakage*), penyetelan ambang operasional $\tau = 0,7941$ ($\text{FPR} \le 1,0\%$), dan *hardening* daftar tepercaya (*whitelist*) yang mengecualikan platform *User-Generated Content* (UGC) serta *wildcard* TLD. Pendekatan *Host-Only* meningkatkan ROC-AUC transfer lintas dataset menjadi 0,6960 (PhiUSIIL $\to$ ISCX, Random Forest) dan 0,7042–0,7662 (ISCX $\to$ PhiUSIIL), mencapai ROC-AUC 0,9440 dan F1-Score 85,29% pada sumber ketiga independen (OpenPhish + Tranco Top Sites, 4.311 host unik), sementara *hardening whitelist* menekan celah lolos *phishing* sebesar 93,04% (dari 1.107 menjadi 77 URL). Seluruh mekanisme diintegrasikan ke dalam purwarupa aplikasi pertahanan siber AegisAI beserta keterbatasan evaluasinya secara transparan.

**Kata Kunci:** *Defensive AI*, Deteksi *Phishing*, *Shortcut Learning*, Representasi *Host-Only*, *Whitelist Hardening*, *GroupKFold*.

---

## ABSTRACT

*Machine learning-based phishing Uniform Resource Locator (URL) detection systems frequently report above 99% accuracy on public benchmark datasets, yet suffer severe performance degradation under out-of-distribution evaluation. This study conducts an empirical audit of shortcut learning across two public benchmarks: UCI PhiUSIIL (231,790 unique URLs) and ISCX-URL2016 (44,839 unique URLs). Our structural audit reveals that 100.00% of legitimate URLs in PhiUSIIL (134,825 samples) lack path or query components (0.00% with path/query) and strictly follow the `https://www.<host>` format, whereas 100.00% of legitimate URLs in ISCX-URL2016 contain paths with severe host redundancy (34,993 URLs concentrated on 310 unique hosts; 112.88 URLs/host). Exploiting this artifact, a trivial single-line regular expression (`^https://www\.[^/?#]+$`) achieves a 99.69% F1-score on PhiUSIIL, matching complex ML ensembles, but collapses to a 35.91% F1-score with zero True Negatives on ISCX-URL2016. Bidirectional cross-dataset transfer using 34 raw lexical features yields only 0.4951 ROC-AUC (PhiUSIIL to ISCX, Random Forest), and canonical URL normalization alone (32 features) fails to restore transferability (0.4675 ROC-AUC). To mitigate this spurious correlation, we propose a Host-Only representation (19 pure host-level lexical features) paired with registered-domain GroupKFold cross-validation (zero domain leakage), operational threshold tuning ($\tau = 0.7941$ targeting $\text{FPR} \le 1.0\%$), and a hardened brand whitelist excluding User-Generated Content (UGC) platforms and broad TLD wildcards. The Host-Only approach elevates cross-dataset ROC-AUC to 0.6960 (PhiUSIIL to ISCX) and 0.7042–0.7662 (ISCX to PhiUSIIL), achieves 0.9440 ROC-AUC and 85.29% F1-score on an independent third-source feed (OpenPhish + Tranco Top Sites, 4,311 hosts), and reduces whitelist phishing bypasses by 93.04% (from 1,107 to 77 URLs). All components are integrated into the AegisAI defensive web prototype with transparent reporting of empirical limitations.*

**Keywords:** *Defensive AI*, *Phishing Detection*, *Shortcut Learning*, *Host-Only Features*, *Whitelist Hardening*, *GroupKFold*.

---

## 1. PENDAHULUAN

Serangan *phishing* tetap menjadi salah satu vektor ancaman siber yang paling dominan sebagai pintu masuk pencurian kredensial (*credential harvesting*), penipuan finansial, dan penyebaran perangkat lunak pemeras (*ransomware*) `[SITASI DIPERLUKAN]`. Untuk menghadapi pertumbuhan domain berbahaya yang terus bermunculan dengan masa hidup singkat `[SITASI DIPERLUKAN]`, pendekatan deteksi berbasis pembelajaran mesin (*Machine Learning*) yang mengekstrak fitur leksikal dari *Uniform Resource Locator* (URL) banyak diadopsi pada gerbang email, ekstensi peramban, maupun sistem pertahanan jaringan `[SITASI DIPERLUKAN]`.

Berbagai studi mutakhir pada dataset publik skala besar melaporkan performa klasifikasi di atas 99% `[SITASI DIPERLUKAN]`, antara lain menggunakan dataset UCI PhiUSIIL (Prasad & Chandra, 2023) dan ISCX-URL2016 (Mamun dkk., 2016). Akan tetapi, model dengan akurasi sangat tinggi di laboratorium sering mengalami kegagalan saat diterapkan pada lalu lintas web nyata—misalnya menandai URL sah perbankan atau portal akademik nasional yang memiliki jalur direktori panjang (seperti `/login.jsp` atau `/profil/sejarah`) sebagai tautan *phishing* berisiko tinggi. Fenomena ini mengindikasikan adanya *shortcut learning*, yakni kondisi ketika model lebih mengandalkan korelasi palsu (*spurious correlations*) dan artefak pengumpulan data dibandingkan pola ancaman yang esensial `[SITASI DIPERLUKAN]`.

Selain masalah generalisasi fitur leksikal, sistem pertahanan berbasis daftar tepercaya (*whitelist*) konvensional juga menghadapi celah penyalahgunaan (*whitelist evasion*). Penyerang kerap menghosting halaman *phishing* pada platform *User-Generated Content* (UGC) bereputasi tinggi (seperti Google Docs atau Google Sites) maupun subdomain instansi yang kurang terawat sehingga lolos dari pemeriksaan daftar putih yang menggunakan pencocokan akhiran (*suffix matching*) atau *wildcard* domain tingkat atas `[SITASI DIPERLUKAN]`.

Berdasarkan permasalahan tersebut, penelitian ini merumuskan empat fokus utama:
1. Mengaudit secara kuantitatif artefak struktural, redundansi host, dan gejala *shortcut learning* pada dataset UCI PhiUSIIL dan ISCX-URL2016.
2. Menguji kemampuan transfer lintas dataset dua arah antara fitur lengkap (34 fitur), fitur ternormalisasi (32 fitur), dan representasi *Host-Only* (19 fitur) tanpa kebocoran domain latih–uji (*zero domain leakage*).
3. Mengevaluasi dan memperkuat mekanisme *whitelist* untuk menutup celah lolosnya URL *phishing* berbasis platform UGC dan subdomain.
4. Mengimplementasikan arsitektur pertahanan berlapis (*Defense-in-Depth*) ke dalam platform web defensif **AegisAI**, sekaligus memvalidasinya pada sumber data independen di luar dataset latih.

Penelitian ini diharapkan memberikan kontribusi praktis berupa metodologi evaluasi model deteksi *phishing* yang lebih jujur terhadap bias dataset, rancangan representasi fitur *Host-Only* yang tangguh terhadap variasi jalur direktori (*path*), serta purwarupa platform pertahanan siber terpadu yang dapat dijalankan secara lokal untuk keperluan edukasi dan riset keamanan informasi.

---

## 2. TINJAUAN PUSTAKA

### 2.1 Tolok Ukur Dataset Deteksi *Phishing*
Pengembangan model deteksi URL berbahaya sangat bergantung pada kualitas korpus tolok ukur yang digunakan:
- **UCI PhiUSIIL Phishing URL Dataset** (Prasad & Chandra, 2023): Dataset berskala besar yang menghimpun ratusan ribu URL sah dan *phishing* beserta fitur leksikal serta struktur halaman web (*Document Object Model* / DOM). Pada berkas kurasi yang diaudit dalam penelitian ini terdapat 231.790 URL unik terdeduplikasi kanonikal (134.825 URL sah dan 96.965 URL *phishing*).
- **ISCX-URL2016** (Mamun dkk., 2016): Dataset dari *Canadian Institute for Cybersecurity* (UNB) yang disusun untuk analisis leksikal URL multi-kelas. Subset biner kurasi yang digunakan dalam penelitian ini memuat 44.839 URL unik (34.993 URL sah dan 9.846 URL *phishing*).

Meskipun kedua dataset tersebut menjadi rujukan luas, perbedaan cara pengumpulan (*crawling*)—seperti pengambilan hanya halaman beranda (*homepage*) pada kelas sah atau pengumpulan banyak sub-halaman dari sedikit situs web—berpotensi menimbulkan bias distribusi apabila tidak diaudit sebelum pemodelan `[SITASI DIPERLUKAN]`.

### 2.2 *Shortcut Learning* dan Kebocoran Data (*Data Leakage*)
*Shortcut learning* terjadi ketika model pembelajaran mesin menemukan aturan keputusan dangkal yang bekerja sangat baik pada distribusi data latih (i.i.d.), tetapi gagal total ketika terjadi pergeseran distribusi (*distribution shift*) `[SITASI DIPERLUKAN]`. Dalam klasifikasi URL, ketergantungan pada fitur seperti keberadaan protokol `https`, awalan `www.`, atau jumlah karakter garis miring (`/`) dapat menyamarkan kelemahan generalisasi model. Di samping itu, pemisahan acak standar (*random split*) pada dataset yang memiliki ratusan URL per host berisiko membocorkan pola domain yang identik antara set latih dan set uji, sehingga menghasilkan estimasi akurasi yang terlalu optimistis; penggunaan pengelompokan berbasis *registered domain* (*GroupKFold* / *GroupShuffleSplit*) diperlukan untuk menegakkan evaluasi *zero domain leakage* `[SITASI DIPERLUKAN]`.

### 2.3 Pertahanan Berlapis (*Defense-in-Depth*) dan *Whitelist Hardening*
Arsitektur pertahanan siber modern memadukan beberapa lapisan kontrol independen agar kelemahan satu lapisan dapat dikompensasi oleh lapisan lain `[SITASI DIPERLUKAN]`. Dalam inspeksi tautan, model probabilistik berbasis host berperan menyaring domain baru yang mencurigakan, sementara *hardened whitelist* menjamin domain institusi resmi tidak mengalami *false alarm* akibat fitur leksikal. Untuk mencegah eksploitasi reputasi pihak ketiga, daftar tepercaya harus mengecualikan layanan UGC serta menghindari pencocokan *wildcard* berbasis akhiran TLD `[SITASI DIPERLUKAN]`.

---

## 3. METODE PENELITIAN

Alur penelitian dilaksanakan melalui lima tahapan terstruktur secara reproduktif melalui skrip otomasi eksperimen (`backend/ml/run_all.py`) tanpa penggunaan data sintetis.

```mermaid
flowchart TD
    A["Dataset Nyata<br/>(PhiUSIIL & ISCX-URL2016)"] --> B["Audit Struktural &<br/>Uji Shortcut Learning"]
    B --> C["Normalisasi Kanonikal URL<br/>(RFC 3986 & tldextract)"]
    C --> D["Ekstraksi 3 Set Fitur:<br/>Original (34), Normalized (32), Host-Only (19)"]
    D --> E["Matriks Eksperimen 24 Skenario<br/>(In-Dataset & Cross-Dataset + Bootstrap 95% CI)"]
    E --> F["Pelatihan Produksi Host-Only RF<br/>(5-Fold GroupKFold & Tuning Ambang FPR <= 1%)"]
    F --> G["Validasi OOD Sumber Ketiga<br/>(OpenPhish + Tranco: 4.311 Host)"]
    G --> H["Whitelist Hardening &<br/>Integrasi Platform Web AegisAI"]
```

### 3.1 Pengumpulan Data dan Eliminasi Kebocoran Waktu Target
Penelitian memanfaatkan tiga sumber data nyata:
1. **UCI PhiUSIIL** (Prasad & Chandra, 2023): 235.795 baris mentah, menghasilkan **231.790 URL unik** setelah pembersihan dan deduplikasi kanonikal (134.825 sah; 96.965 *phishing*). Seluruh fitur konten halaman web/DOM bawaan PhiUSIIL (seperti `LineOfCode`, `HasTitle`, dan `NoOfPopup`) dibuang 100% guna mencegah *target-time data leakage* serta latensi pengunduhan halaman pada skenario deteksi pra-akses.
2. **ISCX-URL2016** (Mamun dkk., 2016): 45.343 baris mentah, menghasilkan **44.839 URL unik** (34.993 sah; 9.846 *phishing*).
3. **Sumber Independen Ketiga (Out-of-Distribution / OOD)**: Gabungan umpan ancaman aktif **OpenPhish Community Feed** (260 host *phishing*) dan **Tranco Top 1M Sites** (4.051 host sah), total **4.311 host unik** yang disaring agar memiliki irisan nol pada level *registered domain* terhadap seluruh data latih.

### 3.2 Audit Dataset, Normalisasi Kanonikal, dan Tiga Ruang Fitur
Audit dataset menghitung statistik jumlah host unik, rasio URL per host, persentase awalan `www.`, persentase protokol `https`, persentase keberadaan *path*/*query*, serta median panjang URL per kelas. Untuk membuktikan *shortcut learning* secara matematis, diuji satu aturan ekspresi reguler (`^https://www\.[^/?#]+$`) dan pohon keputusan dangkal (`DecisionTreeClassifier`, `max_depth=3`) pada kedua dataset.

Selanjutnya diterapkan normalisasi kanonikal (penyeragaman huruf kecil, penghapusan port standar `:80`/`:443`, resolusi segmen titik RFC 3986, serta ekstraksi *registered domain* berbasis *Public Suffix List* melalui `tldextract`) dan dibandingkan tiga setelan fitur:
1. **Original (34 Fitur):** Fitur leksikal penuh mencakup panjang URL, jumlah tanda garis miring, panjang *path*, serta parameter *query*.
2. **Normalized (32 Fitur):** Fitur leksikal setelah normalisasi skema, `www.`, dan *trailing slash* tanpa `is_https` serta `char_continuation_rate`.
3. **Host-Only (19 Fitur):** Fitur leksikal murni pada komponen *host* (`host_length`, `is_ip`, `has_port`, `dot_count`, `hyphen_count`, `underscore_count`, `digit_count`, `digit_ratio`, `letter_count`, `letter_ratio`, `special_char_count`, `special_char_ratio`, `subdomain_count`, `domain_entropy`, `has_punycode`, `is_shortener`, `suspicious_tld`, `suspicious_keyword_count`, dan `brand_in_subdomain`) dengan membuang seluruh informasi *path* dan *query*.

### 3.3 Matriks Eksperimen 24 Skenario dan *Cluster Bootstrap*
Matriks eksperimen mengevaluasi 3 setelan fitur $\times$ 4 skenario evaluasi (*In-Dataset PhiUSIIL*, *In-Dataset ISCX*, *Cross PhiUSIIL $\to$ ISCX*, *Cross ISCX $\to$ PhiUSIIL*) $\times$ 2 algoritma (*Random Forest* dan *HistGradientBoosting*). Pemisahan data menerapkan *GroupShuffleSplit* berdasarkan *registered domain* (*zero domain leakage*). Interval kepercayaan 95% (*95% CI*) dihitung melalui prosedur *Cluster Bootstrap* sebanyak 200 iterasi *resampling* pada klaster *registered domain*.

### 3.4 Pelatihan Model Produksi, Penyetelan Ambang, dan *Whitelist Hardening*
Model produksi menggunakan *Random Forest* pada 19 fitur *Host-Only* yang dilatih pada gabungan data latih terdeduplikasi (**179.910 host unik** dari total 224.180 host unik gabungan PhiUSIIL + ISCX) dengan validasi silang **5-Fold `GroupKFold`** per *registered domain*. Ambang klasifikasi $\tau$ dipilih murni dari kurva ROC validasi data latih untuk menargetkan $\text{FPR} \le 1,0\%$, menghasilkan ambang operasional **$\tau = 0,7941$**.

Pada lapisan daftar tepercaya, dilakukan *hardening* terhadap daftar putih lama dengan: (1) pencocokan ketat *registered domain* via `tldextract` (menggantikan `.endswith`), (2) penghapusan aturan *wildcard* TLD (`.go.id`, `.ac.id`), dan (3) pengecualian mutlak 19 domain platform UGC/hosting bebas seperti `docs.google.com`, `sites.google.com`, `drive.google.com`, `firebaseapp.com`, `workers.dev`, `pages.dev`, dan `medium.com`.

### 3.5 Integrasi Sistem Web AegisAI
Seluruh mesin pertahanan diintegrasikan pada arsitektur *FastAPI* (backend) dan *React + Tailwind CSS* (frontend) dengan tiga modul demonstrasi berbasis aturan (*rule-based demo*) tambahan—yakni *Prompt Guard* 6 lapis, *Network IDS Log Analyzer*, dan *Payload Inspector*—yang secara eksplisit diberi status belum dievaluasi kuantitatif pada tolok ukur publik agar terhindar dari klaim berlebihan (*over-claim*).

---

## 4. HASIL DAN PEMBAHASAN

Seluruh angka pada bagian ini bersumber langsung dari keluaran eksekusi nyata pada `docs/tables.md` dan `backend/results/`.

### 4.1 Audit Bias Struktural dan Bukti Matematis *Shortcut Learning*
Audit dataset (Tabel 1) memperlihatkan ketimpangan struktural yang ekstrem antara PhiUSIIL dan ISCX-URL2016.

**Tabel 1.** Audit Karakteristik, Redundansi Host, dan Bias Struktural Dataset
| Metrik Karakteristik | PhiUSIIL (Legitimate) | PhiUSIIL (Phishing) | ISCX-URL2016 (Legitimate) | ISCX-URL2016 (Phishing) |
|:---|:---:|:---:|:---:|:---:|
| **Jumlah Sampel Unik** | 134.825 | 96.965 | 34.993 | 9.846 |
| **Jumlah Host Unik** | 134.825 | 84.293 | **310 (Redundan)** | 4.804 |
| **Rasio URL per Host** | 1,00 | 1,15 | **112,88** | 2,05 |
| **Persentase URL Berbagi Host** | 0,00% | 16,45% | **99,90%** | 63,04% |
| **Persentase Awalan `www.`** | **100,00%** | 41,99% | **0,39%** | 42,38% |
| **Persentase Protokol HTTPS** | **100,00%** | 48,48% | 4,68% | 1,75% |
| **Persentase Ber-*Path* / *Query*** | **0,00% (Artefak)** | 28,04% | **100,00%** | 96,56% |
| **Median Panjang URL** | 27,0 | 34,0 | 101,0 | 68,0 |

Pada PhiUSIIL, 0 dari 134.825 URL sah memiliki *path* atau *query* (0,00%), seluruhnya berawalan `www.` dan berprotokol HTTPS. Sebaliknya, pada ISCX-URL2016, 100,00% URL sah memiliki *path*, dan 34.993 URL sah hanya berasal dari 310 host unik (99,90% berbagi host). Pengujian aturan *shortcut* pada Tabel 2 mengonfirmasi hipotesis tersebut: satu baris regex `^https://www\.[^/?#]+$` memperoleh F1-Score **99,69%** pada PhiUSIIL (Akurasi 99,74%; Precision 100,00%; Recall 99,38%), hampir menyamai model kompleks, tetapi langsung runtuh pada ISCX-URL2016 dengan F1-Score **35,91%**, Akurasi **21,88%**, ROC-AUC **50,00%**, dan *True Negative* = 0 (seluruh URL sah ber-*path* keliru diblokir).

**Tabel 2.** Bukti Empiris *Shortcut Learning* (*Regex Baseline* vs *Decision Tree*)
| Metode Evaluasi | Dataset Uji | Akurasi | Precision | Recall | F1-Score | ROC-AUC | Catatan Fenomena |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---|
| **Regex `^https://www\.[^/?#]+$`** | PhiUSIIL | 99,74% | 100,00% | 99,38% | **99,69%** | 99,69% | Menyamai model ML akibat artefak `www`+HTTPS |
| **Regex `^https://www\.[^/?#]+$`** | ISCX-URL2016 | 21,88% | 21,88% | 100,00% | **35,91%** | 50,00% | Seluruh URL sah ber-*path* salah diblokir (TN=0) |
| **Decision Tree (depth=3)** | PhiUSIIL | - | - | - | 99,61% | 99,61% | Aturan: `slash_count <= 2.5` & `is_https > 0.5` |
| **Decision Tree (depth=3)** | ISCX-URL2016 | - | - | - | 96,73% | 97,75% | Aturan: `url_length <= 82.5` & `subdomain <= 0.5` |

### 4.2 Matriks Eksperimen Transfer Lintas Dataset dan Solusi *Host-Only*
Hasil matriks eksperimen 24 skenario (cuplikan lintas dataset pada Tabel 3) memperlihatkan bahwa fitur *Original* (34 fitur) menghasilkan kinerja *in-dataset* sangat tinggi (ROC-AUC 0,9990 pada PhiUSIIL dan 0,9974 pada ISCX untuk Random Forest), namun gagal total saat ditransfer ke ISCX (ROC-AUC **0,4951** [0,4924, 0,4975] untuk Random Forest dan **0,2794** [0,2309, 0,3362] untuk HistGradientBoosting, dengan Recall@FPR0.1% = 0,0000). Normalisasi teks URL saja (32 fitur) belum memperbaiki masalah karena bias *path* tetap melekat (ROC-AUC transfer PhiUSIIL $\to$ ISCX turun ke **0,4675** untuk Random Forest).

Sebaliknya, pemangkasan seluruh informasi *path* dan *query* melalui representasi **Host-Only (19 Fitur)** secara konsisten memulihkan kemampuan generalisasi lintas domain di atas probabilitas acak: pada transfer PhiUSIIL $\to$ ISCX, ROC-AUC naik dari 0,4951 ke **0,6960** [0,6008, 0,7652] dengan Precision **84,21%** dan Recall@FPR0.1% **0,4098**; sedangkan pada transfer ISCX $\to$ PhiUSIIL, ROC-AUC mencapai **0,7042** [0,6846, 0,7257] (Random Forest) dan **0,7662** [0,7400, 0,7921] (HistGradientBoosting). Interval kepercayaan yang relatif lebar mencerminkan variansi antar-domain pada evaluasi *cluster bootstrap*.

**Tabel 3.** Perbandingan Transfer Lintas Dataset 3 Setelan Fitur + *Cluster Bootstrap* 95% CI
| Setelan Fitur | Skenario Transfer | Model | ROC-AUC [95% CI] | Recall @ FPR 0,1% | F1-Score | Precision | Recall |
|:---|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| Original (34 Fitur) | Cross PhiUSIIL $\to$ ISCX | Random Forest | 0,4951 [0,4924, 0,4975] | 0,0000 | 42,15% | 26,70% | 100,00% |
| Original (34 Fitur) | Cross PhiUSIIL $\to$ ISCX | HistGradientBoosting | 0,2794 [0,2309, 0,3362] | 0,0000 | 42,15% | 26,70% | 100,00% |
| Normalized (32 Fitur) | Cross PhiUSIIL $\to$ ISCX | Random Forest | 0,4675 [0,4525, 0,4766] | 0,0000 | 42,15% | 26,70% | 100,00% |
| **Host-Only (19 Fitur)** | **Cross PhiUSIIL $\to$ ISCX** | **Random Forest** | **0,6960 [0,6008, 0,7652]** | **0,4098** | **57,21%** | **84,21%** | **43,32%** |
| **Host-Only (19 Fitur)** | **Cross PhiUSIIL $\to$ ISCX** | **HistGradientBoosting** | **0,6755 [0,5730, 0,7551]** | **0,4098** | **57,02%** | **84,14%** | **43,12%** |
| **Host-Only (19 Fitur)** | **Cross ISCX $\to$ PhiUSIIL** | **Random Forest** | **0,7042 [0,6846, 0,7257]** | **0,0000** | **63,01%** | **51,00%** | **82,42%** |
| **Host-Only (19 Fitur)** | **Cross ISCX $\to$ PhiUSIIL** | **HistGradientBoosting** | **0,7662 [0,7400, 0,7921]** | **0,2056** | **62,97%** | **50,49%** | **83,64%** |

### 4.3 Dekomposisi Sistem dan Efektivitas *Whitelist Hardening*
Pada set uji *hold-out* gabungan (`test_split.csv`, 53.189 URL dan 44.271 host unik terdeduplikasi dengan pemisahan *zero domain leakage*), model *Host-Only ML* dan sistem gabungan (*Combined System*) mencatat metrik yang setara (tingkat URL: Akurasi **82,07%**, Precision **98,01%**, Recall **55,59%**, F1 **70,94%**, ROC-AUC **83,07%**; tingkat host unik: Akurasi **82,20%**, Precision **97,65%**, Recall **56,29%**, F1 **71,41%**, ROC-AUC **83,81%**). Kesetaraan ini wajar terjadi karena pembagian *GroupShuffleSplit* memisahkan domain merek resmi dari set uji sehingga kontribusi proteksi *whitelist* terhadap domain resmi tidak terukur pada split tersebut.

Sementara itu, audit khusus terhadap 106.811 URL *phishing* nyata (Tabel 4) menunjukkan bahwa *whitelist* lama meloloskan **1.107 URL *phishing*** (1.002 pada PhiUSIIL dan 105 pada ISCX) akibat pencocokan akhiran yang longgar serta masuknya platform UGC. Setelah *hardening*, jumlah lolos turun menjadi **77 URL** (74 pada PhiUSIIL dan 3 pada ISCX), menghasilkan **reduksi celah lolos sebesar 93,04%**.

**Tabel 4.** Audit Keamanan *Whitelist* Sebelum vs Sesudah *Hardening*
| Skenario Pengujian *Whitelist* | *Whitelist* Lama | *Whitelist* Baru (*Hardened*) | Dampak Keamanan |
|:---|:---:|:---:|:---|
| **Phishing Lolos sebagai SAFE (PhiUSIIL)** | 1.002 URL | 74 URL | Reduksi penyusupan subdomain/UGC |
| **Phishing Lolos sebagai SAFE (ISCX)** | 105 URL | 3 URL | Eliminasi celah Google Docs/Sites |
| **Total Phishing Menembus Whitelist** | **1.107 URL** | **77 URL** | **Peningkatan Keamanan 93,04%** |

### 4.4 Evaluasi Independen Sumber Ketiga dan Keterbatasan Metodologis
Model produksi *Host-Only Random Forest* (5-Fold *GroupKFold* CV ROC-AUC = **0,8456**; ambang operasional **$\tau = 0,7941$**; FPR validasi = **1,00%**) diuji pada sumber ketiga OOD (OpenPhish + Tranco, **4.311 host unik**: 260 *phishing*, 4.051 sah). Model produksi mencatat **ROC-AUC 0,9440**, **F1-Score 85,29%**, **Precision 82,67%**, **Recall 88,08%**, dan **Akurasi 98,17%** (TP=229, FP=48, TN=4.003, FN=31).

Namun, penelitian ini juga melaporkan secara jujur dua temuan kritis dan keterbatasan evaluasi:
1. **Sensitivitas Definisi *Public Suffix List* (PSL) & Bias Tranco:** Karena 100% sampel sah dari Tranco Top 1M berupa *apex domain* (0 host sah bersubdomain), aturan tunggal `has_subdomain` di bawah PSL *Non-Private* (ICANN-only) menghasilkan F1 **94,09%** (231 dari 260 host *phishing* terhitung bersubdomain) dan model 2-fitur `[host_length, subdomain_count]` menghasilkan F1 **88,05%**, melampaui F1 model produksi (**85,29%**). Sebaliknya, di bawah PSL *Private* lengkap (yang mengakui layanan gratis seperti `workers.dev`), aturan subdomain runtuh ke F1 **12,95%** (hanya 18 dari 260 *phishing* bersubdomain). Fakta ini menegaskan perlunya pelaporan metrik terdekomposisi tanpa klaim keunggulan mutlak.
2. **Dampak *Base-Rate Fallacy*:** Pada FPR terukur 1,18% dan TPR 88,08%, estimasi presisi operasional sangat dipengaruhi prevalensi: pada prevalensi insiden aktif 5,0% presisi mencapai **79,64%**, turun menjadi **42,88%** pada prevalensi 1,0%, dan **6,93%** pada prevalensi sangat rendah 0,1% (1 *phishing* per 1.000 tautan). Oleh sebab itu, sistem menempatkan lapisan *whitelist* dan inspeksi heuristik sebagai kompensasi di lingkungan produksi.
3. **Status Modul Komplementer AegisAI:** Modul web *Prompt Guard*, *Network IDS Analyzer*, dan *Payload Inspector* pada platform AegisAI berfungsi sebagai purwarupa pertahanan berlapis berbasis aturan deterministik (*rule-based demo*) dan belum dievaluasi pada korpus benchmark publik berskala besar.

---

## 5. KESIMPULAN DAN SARAN

Penelitian ini menunjukkan bahwa tingginya metrik akurasi (>99%) pada tolok ukur deteksi *phishing* publik tidak menjamin kesiapan operasional di dunia nyata akibat fenomena *shortcut learning*. Pada UCI PhiUSIIL, ketiadaan *path* pada 100% kelas sah memungkinkan aturan regex satu baris mencapai F1 99,69% namun gagal total pada ISCX-URL2016 (F1 35,91%; TN=0). Dengan meniadakan fitur *path*/*query* melalui representasi **Host-Only (19 fitur)** dan menerapkan validasi *GroupKFold* berbasis *registered domain*, kemampuan transfer lintas dataset berhasil dipulihkan dari ROC-AUC 0,4951 menjadi 0,6960–0,7662 serta mencapai ROC-AUC 0,9440 (F1 85,29%) pada umpan independen OpenPhish + Tranco. *Hardening* daftar tepercaya berbasis *registered domain* juga menekan celah penyusupan platform UGC sebesar 93,04% (dari 1.107 menjadi 77 URL).

Untuk pengembangan lanjutan, disarankan: (1) penyusunan dataset tolok ukur nasional yang mencakup URL sah ber-*path* dan bersubdomain dari institusi Indonesia, (2) integrasi telemetri sertifikat TLS/umur domain secara *real-time* tanpa membocorkan informasi waktu target, serta (3) evaluasi kuantitatif terpisah bagi modul *Prompt Guard* dan *IDS Analyzer* menggunakan tolok ukur khusus seperti *JailbreakBench* `[SITASI DIPERLUKAN]`.

---

## UCAPAN TERIMA KASIH

Penulis menyampaikan terima kasih kepada Bapak Muhammad Sidik Asyaky, S.T., M.T. selaku dosen pengampu mata kuliah Keamanan Informasi (KP70065004) di Program Studi Informatika, Fakultas Teknik, Universitas Siliwangi atas bimbingan dan arahan akademik selama penyusunan proyek dan artikel ini.

---

## DAFTAR PUSTAKA

1. Mamun, M. S. I., Rathore, M. A., Lashkari, A. H., Stakhanova, N., & Ghorbani, A. A. (2016). Detecting Malicious URLs Using Lexical Analysis. *Network and System Security (NSS 2016), Lecture Notes in Computer Science (LNCS)*, vol. 9955, hal. 467–482. Springer, Cham. https://doi.org/10.1007/978-3-319-46298-1_30.
2. Prasad, A., & Chandra, S. (2023). PhiUSIIL: A diverse and comprehensive dataset for phishing URL detection. *Computers & Security*, 134, 103545. https://doi.org/10.1016/j.cose.2023.103545.
3. `[SITASI DIPERLUKAN — Tambahkan referensi laporan tren phishing/ransomware global, shortcut learning dalam ML, GroupKFold/data leakage, serta standar pertahanan berlapis/JailbreakBench sesuai penanda pada teks]`.
