# Indeks Tangkapan Layar Antarmuka AegisAI [DRAFT]

Dokumen ini memuat katalog resmi 31 tangkapan layar antarmuka pengguna (UI) sistem **AegisAI (Defensive AI)**. Seluruh gambar ditangkap secara otomatis langsung dari antarmuka web aktif (`http://localhost:5173`) yang terhubung dengan backend FastAPI (`http://localhost:8000`).

---

## Ringkasan Verifikasi Integritas & Kualitas Tampilan
- **Status Nilai Metrik:** Bebas dari nilai anomali (`NaN`, `undefined`, atau `null`). Seluruh metrik model produksi dan dekomposisi sistem dimuat secara dinamis dari `backend/results/production_model_metrics.json` dan `backend/results/metrics.json`.
- **Keamanan Kredensial:** Bebas dari kebocoran API Key (tidak ada token Google AI Studio / Gemini API Key yang ditampilkan pada log, header, maupun chat payload).
- **Integritas Akademik:** Modul berbasis aturan (*Rule-Based Demo*) secara eksplisit menampilkan label kejujuran ilmiah (*"Rule-Based Demo (Belum Dievaluasi pada Benchmark Publik)"*).
- **Bebas Jendela Eksternal:** Seluruh tangkapan layar hanya menampilkan halaman aplikasi web, tanpa jendela terminal, editor, atau berkas konfigurasi rahasia.

---

## Katalog 31 Tangkapan Layar Resmi

| No | Nama Berkas | Halaman / Tab | Kondisi | Input yang Digunakan | Resolusi | Tanggal | Keterangan Netral yang Terlihat |
|:---:|:---|:---|:---|:---|:---:|:---:|:---|
| 01 | `01_pemeriksa_tautan_awal_terang_desktop.png` | Pemeriksa Tautan | Keadaan Awal | Kosong | 1280x850 | 2026-11-22 | Formulir input URL, preset pilihan tautan, dan panduan penggunaan mode terang desktop. |
| 02 | `02_pemeriksa_tautan_sah_detail_terang_desktop.png` | Pemeriksa Tautan | Hasil URL Sah | `https://unsil.ac.id/profil/sejarah` | 1280x850 | 2026-11-22 | Status SAFE dengan rincian akordeon "Kenapa hasilnya begini?" terbuka menampilkan estimasi ML, whitelist, dan heuristik. |
| 03 | `03_pemeriksa_tautan_ancaman_detail_terang_desktop.png` | Pemeriksa Tautan | Hasil URL Mencurigakan | `http://mandiri-livin-auth-login.xyz/update-pin` | 1280x850 | 2026-11-22 | Status THREAT/PHISHING dengan rincian akordeon terbuka menampilkan probabilitas model host-only dan peringatan TLD berisiko. |
| 04 | `04_pemeriksa_tautan_tanpa_skema_terang_desktop.png` | Pemeriksa Tautan | Input Tanpa Skema | `unsil.ac.id/profil/sejarah` | 1280x850 | 2026-11-22 | Penanganan otomatis input tanpa awalan http/https melalui normalisasi skema sebelum inferensi. |
| 05 | `05_pemeriksa_tautan_input_panjang_terang_desktop.png` | Pemeriksa Tautan | Pesan Batas Panjang | URL panjang (> 2048 karakter) | 1280x850 | 2026-11-22 | Munculnya pesan validasi peringatan operasional bahwa panjang karakter melebihi batas 2048 karakter. |
| 06 | `06_pemeriksa_tautan_error_backend_terang_desktop.png` | Pemeriksa Tautan | Error Ramah Backend | `https://server-down-test.com` (simulasi offline) | 1280x850 | 2026-11-22 | Spanduk error ramah saat backend tidak terhubung disertai tombol "Coba lagi" untuk pemulihan. |
| 07 | `07_pelindung_chatbot_awal_terang_desktop.png` | Pelindung Chatbot | Keadaan Awal | Kosong | 1280x850 | 2026-11-22 | Area input prompt, tombol preset serangan, dan label keterangan *Rule-Based Demo*. |
| 08 | `08_pelindung_chatbot_injeksi_terang_desktop.png` | Pelindung Chatbot | Hasil Prompt Injeksi | Payload Jailbreak / DAN | 1280x850 | 2026-11-22 | Deteksi serangan manipulasi prompt dengan tanda tangan aturan yang cocok (*pattern matched*). |
| 09 | `09_pelindung_chatbot_aman_terang_desktop.png` | Pelindung Chatbot | Hasil Prompt Aman | *"Bagaimana prinsip enkripsi asimetris RSA..."* | 1280x850 | 2026-11-22 | Status prompt aman tanpa kecocokan aturan jahat, siap diteruskan ke model bahasa. |
| 10 | `10_analisis_log_awal_terang_desktop.png` | Analisis Log Jaringan | Keadaan Awal | Kosong | 1280x850 | 2026-11-22 | Formulir log input NCSA, preset contoh log, dan label *Rule-Based Demo*. |
| 11 | `11_analisis_log_serangan_terang_desktop.png` | Analisis Log Jaringan | Hasil Contoh Serangan | Log dengan payload SQLi (`UNION SELECT...`) | 1280x850 | 2026-11-22 | Temuan deteksi SQL Injection berbasis tanda tangan URI dan rekomendasi tindakan mitigasi. |
| 12 | `12_analisis_log_normal_terang_desktop.png` | Analisis Log Jaringan | Hasil Contoh Normal | Log akses HTTP 200 normal | 1280x850 | 2026-11-22 | Analisis log bersih tanpa anomali keamanan dengan status lolos inspeksi. |
| 13 | `13_analisis_skrip_awal_terang_desktop.png` | Analisis Skrip | Keadaan Awal | Kosong | 1280x850 | 2026-11-22 | Formulir input skrip teks, preset payload berbahaya, dan keterangan metode inspeksi. |
| 14 | `14_analisis_skrip_berisiko_terang_desktop.png` | Analisis Skrip | Hasil Contoh Berisiko | Perintah PowerShell Encoded Base64 | 1280x850 | 2026-11-22 | Hasil deobfuscation otomatis yang menampilkan perintah tersembunyi dan tingkat keparahan tinggi. |
| 15 | `15_analisis_skrip_normal_terang_desktop.png` | Analisis Skrip | Hasil Contoh Normal | Kode JavaScript fungsi penjumlahan standar | 1280x850 | 2026-11-22 | Skrip dinyatakan aman tanpa indikasi eksekusi perintah berbahaya atau pengaburan kode. |
| 16 | `16_asisten_keamanan_awal_terang_desktop.png` | Asisten Keamanan | Keadaan Awal | Pesan Sambutan | 1280x850 | 2026-11-22 | Pesan perkenalan asisten keamanan siber, label mesin aktif, dan chip sumber acuan standar. |
| 17 | `17_asisten_keamanan_percakapan_gemini_terang_desktop.png` | Asisten Keamanan | Percakapan Gemini | Rekomendasi NIST CSF 2.0 untuk credential harvesting | 1280x850 | 2026-11-22 | Jawaban terstruktur dari model Google Gemini dengan atribusi sumber standar NIST & OWASP. |
| 18 | `18_asisten_keamanan_mode_lokal_terang_desktop.png` | Asisten Keamanan | Mode Fallback Lokal | Pertanyaan mitigasi phishing mode offline | 1280x850 | 2026-11-22 | Tampilan `[Mode Lokal Terbatas]` dari mesin pencarian TF-IDF lokal tanpa akses internet/API key. |
| 19 | `19_asisten_keamanan_penolakan_sopan_terang_desktop.png` | Asisten Keamanan | Penolakan di Luar Topik | Resep membuat kue brownies kukus | 1280x850 | 2026-11-22 | Guardrail percakapan yang menolak secara sopan pertanyaan di luar lingkup keamanan siber. |
| 20 | `20_evaluasi_model_full_terang_desktop.png` | Evaluasi Model | Full Page Terang | Seluruh konten halaman | 1280x850 (Full) | 2026-11-22 | Tampilan lengkap kartu model produksi, matriks eksperimen, audit whitelist, dan dekomposisi sistem. |
| 21 | `21_evaluasi_model_full_gelap_desktop.png` | Evaluasi Model | Full Page Gelap | Seluruh konten halaman mode gelap | 1280x850 (Full) | 2026-11-22 | Tampilan lengkap laboratorium evaluasi model dalam palet warna tema gelap. |
| 22 | `22_evaluasi_model_kartu_produksi_terang_desktop.png` | Evaluasi Model | Potongan Bagian | Kartu Model Produksi Aktif | 1280x165 | 2026-11-22 | Rincian CV ROC-AUC, FPR Validasi Latih, Recall Validasi Latih, Ambang tau, dan Host Data Latih. |
| 23 | `23_evaluasi_model_bukti_shortcut_terang_desktop.png` | Evaluasi Model | Potongan Bagian | Kartu Bukti Shortcut Learning | 1280x250 | 2026-11-22 | Perbandingan performa regex baseline pada PhiUSIIL versus keruntuhan pada ISCX-URL2016. |
| 24 | `24_evaluasi_model_matriks_eksperimen_terang_desktop.png` | Evaluasi Model | Potongan Bagian | Tabel Matriks Eksperimen | 1280x420 | 2026-11-22 | Tabel komparatif 24 skenario transfer lintas dataset lengkap dengan 95% Cluster Bootstrap CI. |
| 25 | `25_evaluasi_model_audit_whitelist_terang_desktop.png` | Evaluasi Model | Potongan Bagian | Kartu Audit Whitelist | 1280x190 | 2026-11-22 | Statistik perbandingan 1.107 tembusan pada whitelist lama vs 77 pada whitelist baru (93.04% reduksi). |
| 26 | `26_evaluasi_model_sumber_ketiga_dekomposisi_terang_desktop.png` | Evaluasi Model | Potongan Bagian | Dekomposisi Sistem & Toggle | 1280x290 | 2026-11-22 | Panel perbandingan ML Only vs Whitelist Only vs Combined System dengan toggle URL / Host Unik. |
| 27 | `27_modal_tentang_terang_desktop.png` | Navigasi / Header | Identitas Proyek | Header aplikasi | 1280x60 | 2026-11-22 | Identitas platform AegisAI, lencana Defensive AI, dan jajaran tab navigasi utama. |
| 28 | `28_pemeriksa_tautan_gelap_desktop.png` | Pemeriksa Tautan | Tema Gelap | Hasil analisis URL sah | 1280x850 | 2026-11-22 | Tampilan kartu hasil verifikasi tautan aman dalam antarmuka mode malam kontras tinggi. |
| 29 | `29_pemeriksa_tautan_terang_mobile.png` | Pemeriksa Tautan | Mobile Viewport | Halaman utama ponsel | 375x812 | 2026-11-22 | Tata letak responsif formulir input tautan pada layar ponsel pintar dengan lebar 375px. |
| 30 | `30_evaluasi_model_terang_mobile.png` | Evaluasi Model | Mobile Viewport | Tab Evaluasi Model pada ponsel | 375x812 | 2026-11-22 | Adaptasi kartu metrik evaluasi model menjadi satu kolom vertikal pada layar ponsel 375px. |
| 31 | `31_navigasi_tab_terang_tablet.png` | Navigasi Tab | Tablet Viewport | Tab Pemeriksa Tautan pada tablet | 768x1024 | 2026-11-22 | Responsivitas bilah navigasi dengan pengguliran horizontal halus pada layar tablet 768px. |

---
*Katalog diperbarui secara otomatis pada 22 November 2026 sebagai aset visual resmi dokumentasi AegisAI.*
