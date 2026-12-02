# Kumpulan Alasan Teknis & Pertanyaan Dosen — Proyek AegisAI
> **Fokus Dokumen:** Khusus berisi alasan pemilihan teknologi, algoritma, dataset, metode evaluasi, parameter, dan desain arsitektur proyek **AegisAI** (*terpisah dari naskah video demo*).

---

## 1. Alasan Pemilihan Tech Stack (Web, Backend, Frontend, & API)

### 1.1 Kenapa Backend pakai Python + FastAPI + Uvicorn + Pydantic (bukan Flask, Laravel, atau Node.js)?
- **Satu ekosistem dengan Machine Learning:** Seluruh library analitik dan ML kami (`scikit-learn`, `pandas`, `numpy`, `joblib`, `tldextract`) berbasis Python ([requirements.txt](file:///c:/ngoding/Defensive%20AI/backend/requirements.txt)). Memakai FastAPI membuat model `phishing_model.joblib` bisa dimuat langsung di memori server tanpa jembatan API tambahan antar-bahasa (seperti jika memakai PHP/Laravel atau Node.js).
- **Validasi Input Ketat (Pydantic):** Untuk aplikasi keamanan siber, validasi tipe, panjang, dan struktur payload API wajib ketat. Pydantic di FastAPI otomatis memvalidasi skema request/response sebelum masuk ke mesin deteksi.
- **Satu Server Terpadu:** FastAPI + Uvicorn tidak hanya melayani endpoint `/api/*`, tetapi sekaligus menyajikan hasil *build* produksi frontend (`frontend/dist`) pada satu port `127.0.0.1:8000` ([main.py](file:///c:/ngoding/Defensive%20AI/backend/app/main.py#L77-L80)), sehingga praktis dijalankan saat demo atau pengujian dosen.

### 1.2 Kenapa Frontend pakai React 19 + Vite + Tailwind CSS v4 (bukan Streamlit, Gradio, atau HTML polos)?
- **Interaktivitas SPA Tanpa Reload:** Aplikasi ini memiliki 6 tab aktif, panel akordeon rincian 3 lapis, tombol sampel uji cepat, *toggle* perbandingan metrik `Tingkat URL` vs `Tingkat Host Unik`, dan pengubah Mode Gelap/Terang. **React 19 + Vite** ([package.json](file:///c:/ngoding/Defensive%20AI/frontend/package.json)) menangani state kompleks tersebut secara instan tanpa *page refresh* seperti pada antarmuka berbasis template klasik atau Streamlit.
- **Tampilan Konsisten & Modern:** **Tailwind CSS v4** dan **Lucide Icons** memungkinkan penyusunan antarmuka standar dashboard SOC (*Security Operations Center*) yang bersih dan mudah dibaca di proyektor/rekaman layar.

### 1.3 Kenapa Asisten Keamanan pakai Google Gemini API + Fallback TF-IDF Lokal?
- **Fleksibilitas Konsultasi (Gemini API):** Model `gemini-flash-lite-latest` ([routes_advisor.py](file:///c:/ngoding/Defensive%20AI/backend/app/api/routes_advisor.py#L13)) memberi jawaban tanya-jawab insiden keamanan yang natural dan kontekstual.
- **Keandalan Offline (TF-IDF + Cosine Similarity):** Basis pengetahuan lokal berbasis `TfidfVectorizer` dan `cosine_similarity` (`scikit-learn`) memastikan fitur Asisten Keamanan tetap bekerja 100% meski API key tidak diisi, kuota habis, atau internet terputus. Input juga tetap disaring `PromptGuard`, dibatasi maksimal 1.000 karakter, dan menolak topik di luar keamanan siber ([routes_advisor.py](file:///c:/ngoding/Defensive%20AI/backend/app/api/routes_advisor.py#L431-L531)).

### 1.4 Kenapa memakai `tldextract` (Public Suffix List) dibanding parsing string biasa atau `.endswith()`?
- Parsing teks biasa (seperti membelah titik `.split('.')` atau `.endswith('.ac.id')`) gagal membedakan domain ganda seperti `.co.id`, `.ac.id`, `.go.id`, atau layanan *hosting* publik (`workers.dev`, `firebaseapp.com`, `github.io`), serta rentan terhadap serangan *combosquatting* seperti `unsil.ac.id.attacker-spoof.com`.
- `tldextract` dengan **Public Suffix List (PSL)** ([train_production_model.py](file:///c:/ngoding/Defensive%20AI/backend/ml/train_production_model.py#L55-L61), [phishing_detector.py](file:///c:/ngoding/Defensive%20AI/backend/app/models/phishing_detector.py#L138-L145)) mengekstrak *registered domain* secara akurat dan konsisten baik saat pelatihan model maupun saat pengecekan *whitelist*.

---

## 2. Alasan Desain Arsitektur & Rekayasa Fitur ML

### 2.1 Kenapa semua fitur konten web (DOM/HTML) bawaan PhiUSIIL dibuang?
- **Mencegah Target-Time Data Leakage:** Evaluasi keamanan tautan seharusnya terjadi *sebelum* browser user membuka dan mengunduh kode HTML target, guna mencegah serangan *zero-day browser exploit* atau *drive-by download* ([METHODOLOGY.md](file:///c:/ngoding/Defensive%20AI/docs/METHODOLOGY.md#L75-L82)).
- **Volatilitas Situs Phishing:** Domain phishing sering berumur sangat pendek atau cepat dimatikan; mengambil fitur DOM saat inferensi sering gagal atau menimbulkan *distribution shift*.
- **Latensi:** Mengunduh halaman penuh dan mem-parsing DOM memakan waktu ratusan milidetik hingga beberapa detik, tidak efisien untuk penyaringan cepat.

### 2.2 Kenapa memilih pendekatan *Host-Only* (19 fitur) alih-alih *Original* (34 fitur) atau *Normalized* (32 fitur)?
- **Artefak Ekstrem pada Dataset:** Pada **UCI PhiUSIIL**, **0,00%** (0 dari 134.825) URL sah memiliki *path/query* (semuanya persis `https://www.<domain>.<tld>`). Sebaliknya di **ISCX-URL2016**, **100,00%** URL sah justru ber-*path*.
- **Normalisasi Saja Tidak Cukup:** Menghapus `is_https` dan awalan `www.` (*Normalized 32 fitur*) tetap memicu *overfitting* pada fitur *path* sehingga transfer PhiUSIIL $\to$ ISCX tetap kolaps (**ROC-AUC 0,4675**).
- **Solusi Host-Only (19 fitur):** Dengan membuang seluruh fitur *path/query* dan hanya menilai ciri leksikal host ([features.py](file:///c:/ngoding/Defensive%20AI/backend/ml/features.py#L9)), model tidak lagi bias terhadap URL Indonesia/kampus yang memakai *path* (seperti `/login.jsp` atau `/profil/sejarah`), dan transfer ROC-AUC lintas dataset naik dari **0,4951** menjadi **0,6960** (Random Forest PhiUSIIL $\to$ ISCX) hingga **0,7662** (HistGradientBoosting ISCX $\to$ PhiUSIIL) ([METHODOLOGY.md](file:///c:/ngoding/Defensive%20AI/docs/METHODOLOGY.md#L121-L147)).

### 2.3 Kenapa pembagian data pakai `GroupShuffleSplit` & `GroupKFold` per *registered domain* (bukan `train_test_split` acak)?
- Audit pada **ISCX-URL2016** menunjukkan **34.993 URL sah** hanya berasal dari **310 host unik** (rata-rata **112,88 URL per host**, `99,90%` berbagi host, [METHODOLOGY.md](file:///c:/ngoding/Defensive%20AI/docs/METHODOLOGY.md#L27-L40)).
- Jika dipecah secara acak per baris URL, domain yang sama akan muncul sekaligus di data latih dan data uji (*data leakage*). Pembagian berbasis `GroupShuffleSplit` dan `5-Fold GroupKFold` per *registered domain* menjamin irisan domain latih dan uji tepat **0** (*Zero Domain Leakage*, [train_production_model.py](file:///c:/ngoding/Defensive%20AI/backend/ml/train_production_model.py#L99-L105)).

### 2.4 Kenapa memakai 3 sumber data nyata (UCI PhiUSIIL, ISCX-URL2016, OpenPhish + Tranco) tanpa data sintetis?
- **PhiUSIIL** (231.790 URL unik) + **ISCX-URL2016** (44.839 URL unik) dipakai untuk membuktikan dan memperbaiki bias lintas-distribusi.
- **Sumber Ketiga Independen** (**OpenPhish + Tranco**, 4.311 host unik non-overlap) dipakai untuk memverifikasi apakah model benar-benar bekerja di umpan ancaman dunia nyata yang belum pernah tersentuh saat pelatihan. Data sintetis dihindari agar seluruh angka evaluasi dapat dipertanggungjawabkan secara empiris.

---

## 3. Alasan Pemilihan Algoritma, Threshold, & Metrik

### 3.1 Kenapa pakai Random Forest (`n_estimators=150`, `max_depth=16`), bukan Deep Learning (LSTM/BERT)?
- Input model berupa **19 fitur tabular leksikal** terstruktur, bukan teks panjang tak terstruktur. Pada fitur tabular, *tree ensemble* seperti **Random Forest** ([train_production_model.py](file:///c:/ngoding/Defensive%20AI/backend/ml/train_production_model.py#L170)) jauh lebih efisien, inferensi sangat cepat di CPU tanpa butuh GPU, stabil terhadap fitur numerik dan biner, serta lebih mudah diinterpretasi dibanding model Deep Learning *black-box*. Kami juga membandingkannya langsung dengan `HistGradientBoosting` di matriks eksperimen 24 skenario.

### 3.2 Kenapa threshold disetel ke $\tau = 0,7941$ (target FPR $\le$ 1%) sehingga Precision 98,01% dan Recall 55,59%, bukan default 0,50?
- Dalam operasional keamanan siber, **False Positive** (salah memblokir situs resmi seperti portal bank atau kampus) sangat merugikan pengguna dan memicu *alert fatigue*.
- Karena prevalensi phishing di lalu lintas nyata sangat kecil (*Base-Rate Fallacy*, [METHODOLOGY.md](file:///c:/ngoding/Defensive%20AI/docs/METHODOLOGY.md#L254-L259)), menaikkan *False Positive Rate* sedikit saja akan merusak presisi efektif di lapangan. Oleh karena itu ambang dipilih melalui validasi silang `GroupKFold` untuk menekan **FPR $\le$ 1%**, menghasilkan **Precision 98,01%**.
- Keterbatasan *Recall* (`55,59%`) pada domain phishing pendek ber-`.com` dikompensasi oleh lapisan pertahanan lain di aplikasi, yaitu **Heuristik IOC dan pengecekan Live DNS/HTTP**.

### 3.3 Kenapa Analisis Log Jaringan pakai *Isolation Forest* + *9 signature Regex* (Hybrid), bukan Supervised ML?
- Log serangan web kerap muncul dalam pola tak terduga atau belum memiliki label lengkap. **9 signature Regex** langsung mengenali serangan eksplisit yang diketahui (SQLi, XSS, LFI, SSRF, Log4j JNDI, Command Injection, Scanner, Config Exposure, RCE), sementara **Isolation Forest** (`contamination=0.05`, [ids_analyzer.py](file:///c:/ngoding/Defensive%20AI/backend/app/models/ids_analyzer.py#L48)) mendeteksi anomali distribusi statistik trafik (`status_code`, panjang endpoint, query string, method POST/PUT, status error) tanpa bergantung pada dataset serangan berlabel penuh.

### 3.4 Kenapa Analisis Skrip pakai *Shannon Entropy* dan pemetaan MITRE ATT&CK?
- **Shannon Entropy:** Secara matematis membedakan kode sumber biasa (rentang normal `3,5 – 4,8`) dengan payload yang dienkripsi, di-*pack*, atau disamarkan dalam *encoding* Base64 panjang (ambang anomali `> 5,3`, [payload_inspector.py](file:///c:/ngoding/Defensive%20AI/backend/app/models/payload_inspector.py#L62-L63)).
- **MITRE ATT&CK & Hash (SHA-256/MD5):** Memberikan taksonomi teknik ancaman standar industri SOC (misal `T1059.001` PowerShell, `T1105` Ingress Tool Transfer, `T1490` Shadow Copy Deletion) sekaligus hash kriptografis siap pakai untuk investigasi lanjutan.

---

## 4. Alasan Desain Pertahanan & Kejujuran Akademik

### 4.1 Kenapa *Whitelist* harus di-*hardening* (mengecualikan Google Docs/Sites dan menghapus wildcard `.go.id`/`.ac.id`)?
- Penyerang sering menyalahgunakan layanan tepercaya (*User-Generated Content* / *hosting* gratis seperti `docs.google.com`, `sites.google.com`, `firebaseapp.com`, `vercel.app`, `workers.dev`) agar link phishing tampak sah ber-HTTPS.
- Selain itu, *wildcard* TLD seperti semua subdomain `.go.id`/`.ac.id` berbahaya apabila ada subdomain instansi yang diretas. Setelah dilakukan *hardening* ([phishing_detector.py](file:///c:/ngoding/Defensive%20AI/backend/app/models/phishing_detector.py#L61-L92)), audit terhadap 106.811 URL phishing membuktikan phishing yang lolos turun dari **1.107 menjadi 77 URL** (**peningkatan keamanan 93,04%**, [METHODOLOGY.md](file:///c:/ngoding/Defensive%20AI/docs/METHODOLOGY.md#L214)).

### 4.2 Kenapa memisahkan "Fitur Penting (Evaluasi Empiris ML)" dengan "Fitur Tambahan (Rule-Based Demo)"?
- **Kejujuran Ilmiah:** Hanya modul **Pemeriksa Tautan** dan **Evaluasi Model** yang melalui pelatihan dataset nyata, uji lintas-dataset, *Cluster Bootstrap*, dan verifikasi sumber ketiga.
- Modul **Pelindung Chatbot** (guardrail 7 lapis), **Analisis Log Jaringan** (*Rule-Based + Isolation Forest*), dan **Analisis Skrip** (*Rule-Based + Shannon Entropy*) dihadirkan untuk melengkapi konsep pertahanan berlapis (*Defense-in-Depth*) dan dilabeli secara eksplisit sebagai *Rule-Based Demo* agar tidak ada klaim metrik AI palsu.

### 4.3 Kenapa mengevaluasi pada dua tingkat (`Tingkat URL` vs `Tingkat Host Unik`) sekaligus mengakui keterbatasan?
- Evaluasi pada **Tingkat URL (53.189)** dan **Tingkat Host Unik (44.271)** memastikan performa model tidak tampak bagus hanya karena ada domain yang berulang berkali-kali.
- Kami juga melaporkan keterbatasan secara terbuka (termasuk perbedaan definisi PSL *Private* vs *ICANN-Only* di mana skor aturan subdomain anjlok dari `94,09%` ke `12,95%`, serta efek *Base-Rate Fallacy* pada prevalensi rendah) karena validasi keamanan siber yang baik harus jujur terhadap *trade-off* operasional, bukan sekadar mengejar angka akurasi 99% yang rapuh di dunia nyata.
