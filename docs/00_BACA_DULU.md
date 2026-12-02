# 00_BACA_DULU: Panduan Cepat & Prosedur Serah Terima (Handoff) Tim AegisAI [DRAFT]

Halo rekan-rekan tim **AegisAI (Kelompok 3 Orang)**! 👋

Folder `docs/` ini telah dipersiapkan secara lengkap dan terstruktur sebagai paket mandiri (*self-contained handoff package*) agar kalian dapat melanjutkan penulisan **Laporan Akhir Tugas Besar Keamanan Informasi (KP70065004 - Topik 1 Defensive AI)**, **Naskah Video Demonstrasi**, dan **Proposal / Artikel Ilmiah PKM-AI** menggunakan asisten AI pilihan masing-masing (ChatGPT, Claude, atau Gemini).

---

## 1. Urutan Membaca Berkas (Reading Order)

Agar memahami konteks ilmiah dan teknis proyek secara bertahap, disarankan membaca berkas dengan urutan berikut:

1. **`00_BACA_DULU.md`** *(Berkas ini)*: Pahami aturan main, apa yang sudah selesai, dan apa yang wajib dikerjakan manusia.
2. **`HANDOFF_KONTEKS.md`**: Pahami ringkasan teknis 4 halaman mengenai arsitektur sistem, audit *shortcut learning*, analisis bias dual PSL, serta template prompt siap pakai.
3. **`tables.md`**: Satu-satunya sumber kebenaran (*single source of truth*) seluruh angka metrik empiris (Tabel 1 s.d. Tabel 7).
4. **`LAPORAN_AKHIR.md`**: Draf naskah laporan lengkap 4 bab (Pendahuluan, Metodologi, Pembahasan, Kesimpulan).
5. **`PKM_AI_OUTLINE.md`** & **`PKM_AI_DRAFT.md`**: Kerangka terstruktur sekaligus draf artikel ilmiah PKM-AI lengkap siap sunting (tinggal melengkapi identitas tim dan `[SITASI DIPERLUKAN]`).
6. **`VIDEO_DEMO_SCRIPT.md`**: Panduan dialog pembicara per menit dan storyboard visual untuk pembuatan video demo 5–10 menit.
7. **`screenshots/SCREENSHOTS_INDEX.md`**: Katalog 31 tangkapan layar antarmuka pengguna resmi untuk disisipkan ke dokumen dan video.
8. **`error_analysis.md`**: Studi kasus kualitatif sampel nyata False Positive dan False Negative.

---

## 2. Cara Cepat Memakai Paket di Obrolan AI (ChatGPT / Claude / Gemini)

Kalian tidak perlu repot menyalin puluhan berkas secara terpisah!

1. **Gunakan Berkas Bundel Tunggal:**  
   Unggah berkas **`SEMUA_DOKUMEN.md`** ke obrolan AI kalian. Berkas tersebut merangkum seluruh dokumen inti (Handoff Konteks, Tabel Hasil, Metodologi, Analisis Error, Laporan Akhir, Outline PKM, Naskah Video, dan README Proyek) dalam satu berkas teks terpadu (~130 KB).
2. **Kirim Prompt Awal (Gunakan Template di `HANDOFF_KONTEKS.md` Bagian H):**  
   Mintalah AI untuk menyusun bab laporan, artikel PKM, atau menyunting dialog video per anggota kelompok.

---

## 3. Apa Saja yang WAJIB Ditambahkan dan Dikerjakan oleh Manusia?

Sistem otomatis telah menuntaskan seluruh eksperimen, pelatihan model ML, audit whitelist, integrasi UI, dan tangkapan layar. Namun, ada beberapa bagian penting yang **secara etika akademik WAJIB dikerjakan oleh manusia**:

1. **Perekaman Video Presentasi (Durasi 5–10 Menit):**
   - Wajib diunggah ke YouTube.
   - **Ketiga anggota kelompok wajib tampil di video** dan berbicara menjelaskan kontribusi masing-masing (rujuk panduan adegan di `VIDEO_DEMO_SCRIPT.md`).
2. **Pengisian Evaluasi Chatbot Kualitatif Manual:**
   - Pada draf laporan atau pengujian kualitatif, terdapat penanda **`[ISI MANUAL]`** terkait penilaian subjektif relevansi jawaban chatbot. Bagian ini wajib diisi dan dinilai langsung oleh manusia.
3. **Penyesuaian Format Laporan Akhir Kampus:**
   - Sesuaikan tata letak halaman, cover judul dengan nama/NPM ketiga anggota kelompok, kata pengantar, dan daftar pustaka sesuai template resmi dosen pengampu.
4. **Penyusunan Proposal PKM-AI:**
   - Kembangkan kerangka dari `PKM_AI_OUTLINE.md` ke format template resmi Simbelmawa Kemdikbudristek.
5. **Pengumpulan Ulang Google Form:**
   - Kumpulkan berkas laporan akhir, draf PKM-AI, dan tautan video YouTube ke Google Form tugas akhir yang disediakan dosen.

---

## 4. Aturan Integritas Ilmiah bagi AI Penulis Laporan

Pastikan kalian dan AI asisten kalian mematuhi aturan keras berikut:
- **DILARANG MENGARANG ANGKA:** Semua angka metrik (Akurasi, F1, ROC-AUC, Precision, Recall, jumlah sampel) **wajib disalin persis dari `tables.md`**. Dilarang membulatkan atau mengarang metrik baru.
- **DILARANG MENGARANG SITASI:** Hanya ada dua sitasi resmi yang telah diaudit dalam proyek ini:
  1. *Prasad & Chandra (2023)* untuk dataset UCI PhiUSIIL (*Computers & Security* 134:103545).
  2. *Mamun dkk. (2016)* untuk dataset ISCX-URL2016 (*NSS 2016*, LNCS 9955).
  Klaim literatur lain wajib ditandai `[SITASI DIPERLUKAN]`.
- **DILARANG KLAIM SUPERIORITAS MUTLAK:** Jangan sebut model "unggul mutlak", "100% sempurna", atau "chatbot valid" tanpa pembuktian. Gunakan frasa ilmiah objektif: *"menunjukkan"* atau *"konsisten dengan hipotesis"*.
- **KEAMANAN KUNCI RAHASIA:** Jangan pernah menempelkan API key rahasia ke dalam berkas, dokumen laporan, atau rekaman video.

---
*Selamat bekerja bersama tim! Pertahankan integritas akademik dan sukses untuk final project AegisAI! 🛡️*
