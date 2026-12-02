# Repositori Dataset Keamanan Tautan (AegisAI)

Direktori ini memuat dataset patokan (*benchmark datasets*) nyata yang digunakan untuk melatih, mengevaluasi, mengaudit, dan memvalidasi generalisasi model pertahanan keamanan URL pada platform **AegisAI (Defensive AI)**.

---

## 1. Dataset Primer: PhiUSIIL Phishing URL Dataset (UCI ID: 967)
- **Sumber:** UCI Machine Learning Repository
- **URL Resmi:** `https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset`
- **Sitasi:** Prasad, A., & Chandra, S. (2023). *PhiUSIIL: A diverse and comprehensive dataset for phishing URL detection*. Computers & Security, 134, 103545. https://doi.org/10.1016/j.cose.2023.103545
- **Lisensi:** Creative Commons Attribution 4.0 International (CC BY 4.0)
- **Ukuran Asli:** 235.795 entri | **Unik Bersih:** 234.205 URL (Legitimate: 134.849, Phishing: 99.356)
- **Artefak Struktural (PENTING):**
  - **100% URL sah (legitimate) berstatus beranda murni tanpa path atau query (0 dari 134.849 memiliki path/query).**
  - 100% URL sah berprotokol HTTPS dan diawali awalan `www.`.
  - Artefak ini menyebabkan model mempelajari korelasi semu (*shortcut learning*) bahwa "adanya path atau ketiadaan www = phishing".

---

## 2. Dataset Sekunder: ISCX-URL2016 Dataset (UNB CIC)
- **Sumber:** Canadian Institute for Cybersecurity (CIC), University of New Brunswick (UNB)
- **URL Resmi:** `https://www.unb.ca/cic/datasets/url-2016.html`
- **Sitasi:** Mamun, M. S. I., Rathore, M. A., Lashkari, A. H., Stakhanova, N., & Ghorbani, A. A. (2016). *Detecting Malicious URLs Using Lexical Analysis*. Network and System Security (NSS 2016), LNCS 9955, pp. 467–482. Springer.
- **Lisensi:** Open for Academic and Educational Research Use
- **Ukuran:** 45.225 URL unik bersih (Legitimate: 35.328, Phishing: 9.897)
- **Karakteristik Struktural:**
  - **100% URL sah (benign) memiliki path direktori lengkap** (misal artikel torrent, ensiklopedia, halaman produk).
  - 95.32% URL sah menggunakan HTTP polos dan hanya 0.39% menggunakan `www.`.
  - Berfungsi sebagai dataset pembanding dan penguji generalisasi lintas dataset (*cross-dataset transfer*) untuk membuktikan efek artefak PhiUSIIL secara empiris.

---

## 3. Dataset Sumber Ketiga: Feed Phishing Terbuka & Host Sah Tranco (Host-Only)
- **Komponen Phishing:** OpenPhish Community Feed (`https://openphish.com/feed.txt`)
  - **Tanggal Unduh:** 21 November 2026
  - **Lisensi:** OpenPhish Free Community Feed (Untuk Penelitian & Non-Komersial)
- **Komponen Sah:** Tranco Research Top 1M Sites (`https://tranco-list.eu/`)
  - **Tanggal Unduh:** 21 November 2026
  - **Lisensi:** Tranco Research List Open License
- **Karakteristik:** Murni berbasis host/domain (*host-only*) untuk mengevaluasi generalisasi model pertahanan tanpa bias fitur path/query.

---

## 4. Standardisasi Label
Untuk seluruh evaluasi keamanan siber pada AegisAI:
- `label = 1`: **Phishing** (Ancaman / Positif)
- `label = 0`: **Legitimate / Benign** (Aman / Negatif)
