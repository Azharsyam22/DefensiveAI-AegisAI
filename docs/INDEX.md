# INDEX: Katalog Berkas & Manifest Dokumentasi AegisAI [DRAFT]

Dokumen ini memuat manifest lengkap seluruh isi folder `docs/` proyek **AegisAI (Defensive AI)**. Seluruh keluaran dokumentasi, hasil evaluasi empiris, visualisasi grafik, dan tangkapan layar tersimpan secara terpusat di dalam folder ini.

---

## 📁 Struktur Direktori Folder docs/

```
docs/
├── 00_BACA_DULU.md                        <- PANDUAN CEPAT: Cara pakai paket di AI Chat & apa yang harus dikerjakan manusia
├── INDEX.md                               <- Berkas ini (katalog & manifest lengkap isi folder docs/)
├── HANDOFF_KONTEKS.md                     <- Dokumen inti handoff (~4 hal): arsitektur, shortcut learning, dual PSL, panduan tim
├── tables.md                              <- Sumber kebenaran tunggal 7 tabel hasil eksperimen resmi (otomatis dari backend/results)
├── METHODOLOGY.md                         <- Dokumentasi lengkap metodologi penelitian, audit data, dan formulasi 19 fitur
├── LAPORAN_AKHIR.md                       <- Draf naskah lengkap Laporan Akhir Tugas Besar Keamanan Informasi (Bab I - V)
├── PKM_AI_OUTLINE.md                      <- Draf outline & kerangka proposal/artikel ilmiah PKM-AI Simbelmawa
├── PKM_AI_DRAFT.md                        <- Draf artikel ilmiah PKM-AI lengkap (Judul, Abstrak ID/EN, Pendahuluan, Metode, Hasil, Kesimpulan)
├── VIDEO_DEMO_SCRIPT.md                   <- Draf naskah video presentasi 5-10 menit per pembicara dan panduan visual
├── README_PROYEK.md                       <- Salinan README.md akar proyek (arsitektur sistem & panduan menjalankan)
├── error_analysis.md                      <- Laporan studi kasus kesalahan prediksi False Positive & False Negative
├── SEMUA_DOKUMEN.md                       <- Bundel teks lengkap gabungan 8 berkas untuk diunggah sekaligus ke AI Chat
├── make_tables.py                         <- [SKRIP INTERNAL]: Skrip Python otomatis pembangun tables.md (tidak perlu untuk tim)
│
├── screenshots/                           <- Katalog 31 tangkapan layar antarmuka pengguna (UI) resmi terverifikasi
│   ├── SCREENSHOTS_INDEX.md               <- Katalog indeks resolusi, tema, kondisi, dan deskripsi netral visual UI
│   ├── 01_pemeriksa_tautan_awal_terang_desktop.png
│   ├── 02_pemeriksa_tautan_sah_detail_terang_desktop.png
│   ├── ... (31 berkas tangkapan layar terstandarisasi) ...
│   └── 31_navigasi_tab_terang_tablet.png
│
├── grafik/                                <- Visualisasi kurva evaluasi performa model resmi
│   ├── roc_curve.png                      <- Kurva ROC (Receiver Operating Characteristic)
│   ├── precision_recall_curve.png         <- Kurva Precision-Recall
│   ├── confusion_matrix.png               <- Matriks Kebingungan (Confusion Matrix)
│   └── feature_importance.png             <- Distribusi bobot kepentingan fitur (Random Forest)
│
└── dokumen_dosen/                         <- Folder khusus berkas acuan pengajar
    └── README_TAMBAHKAN.md                <- Petunjuk untuk menaruh PDF silabus, rubrik nilai, dan template dosen
```

---

## 📌 Deskripsi Peran Masing-Masing Berkas

| Nama Berkas / Folder | Kategori | Peran & Deskripsi Penggunaan bagi Anggota Tim |
|:---|:---:|:---|
| `00_BACA_DULU.md` | Panduan | Wajib dibaca pertama kali. Memuat panduan penggunaan di AI Chat dan daftar tugas yang wajib dikerjakan manusia. |
| `HANDOFF_KONTEKS.md` | Teknis | Rangkuman ilmiah komprehensif mengenai latar belakang tugas, arsitektur 3 lapis, penjelasan shortcut learning, bias dual PSL, dan template prompt AI. |
| `tables.md` | Data | Satu-satunya sumber kebenaran (*single source of truth*) untuk seluruh angka metrik. Diekstraksi otomatis dari `backend/results/`. |
| `LAPORAN_AKHIR.md` | Akademik | Naskah draf lengkap Laporan Akhir Tugas Besar (Bab I Pendahuluan, Bab II Metode, Bab III Pembahasan, Bab IV Kesimpulan). |
| `METHODOLOGY.md` | Teknis | Rincian audit dataset benchmark, protokol pemisahan data *Zero Domain Leakage*, formulasi fitur host-only, dan cluster bootstrap. |
| `PKM_AI_OUTLINE.md` | Usulan | Outline terstruktur artikel/proposal PKM-AI yang menekankan kebaruan audit kritis shortcut learning dan evaluasi sumber ketiga. |
| `PKM_AI_DRAFT.md` | Usulan | Draf artikel ilmiah PKM-AI lengkap (siap disesuaikan dengan sistematika panduan PKM dosen dan diisi sitasi/identitas). |
| `VIDEO_DEMO_SCRIPT.md` | Produksi | Panduan dialog dan alur visual pembicara (durasi 5–10 menit) untuk perekaman video demonstrasi produk di YouTube. |
| `README_PROYEK.md` | Teknis | Salinan panduan instalasi, struktur repositori, dan instruksi eksekusi pipeline evaluasi dari nol. |
| `error_analysis.md` | Analisis | Rincian studi kasus sampel nyata False Positive dan False Negative pada model produksi hold-out. |
| `SEMUA_DOKUMEN.md` | Bundel | Penggabungan teks 8 berkas dokumen utama dalam satu berkas terpadu untuk kemudahan upload sekali klik ke AI chat. |
| `make_tables.py` | Skrip | *Skrip internal otomasi proyek.* Menghasilkan `tables.md` dari berkas JSON di `backend/results/`. Tidak perlu diubah oleh tim. |
| `screenshots/` | Aset Visual | Memuat 31 tangkapan layar antarmuka pengguna resmi bebas dari `NaN`/`undefined`/API key, siap disisipkan ke laporan/video. |
| `grafik/` | Aset Visual | Gambar visualisasi kurva evaluasi model beresolusi tinggi untuk melengkapi bab pembahasan laporan akhir. |
| `dokumen_dosen/` | Wadah | Direktori untuk meletakkan berkas acuan resmi dosen pengampu (silabus, rubrik, dan template laporan kampus). |

---
*Manifest diperbarui pada 22 November 2026 sebagai dokumentasi resmi proyek AegisAI.*
