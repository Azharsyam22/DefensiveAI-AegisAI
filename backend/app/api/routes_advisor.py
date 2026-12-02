import os
import json
import time
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Request
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import requests

from app.schemas.models import AdvisorChatRequest, AdvisorChatResponse
from app.models.prompt_guard import prompt_guard

DEFAULT_GEMINI_MODEL = "gemini-flash-lite-latest"

router = APIRouter(prefix="/advisor", tags=["Interactive AI Security Advisor"])

# Load environment variable safely
def get_stored_gemini_key() -> Optional[str]:
    """Membaca kunci API Google Gemini HANYA dari environment variable (.env / os.environ)."""
    env_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if env_key and env_key.strip():
        return env_key.strip()
    
    # Cek berkas backend/.env jika belum ter-load ke os.environ
    env_paths = [
        os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".env")),
        os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".env"))
    ]
    for p in env_paths:
        if os.path.exists(p):
            try:
                with open(p, "r", encoding="utf-8") as f:
                    for line in f:
                        line = line.strip()
                        if line.startswith("GEMINI_API_KEY="):
                            k = line.split("=", 1)[1].strip()
                            if k:
                                os.environ["GEMINI_API_KEY"] = k
                                return k
            except Exception:
                pass
    return None

# Throttle storage per client IP: IP -> last request timestamp
CLIENT_LAST_REQUEST: Dict[str, float] = {}
THROTTLE_SECONDS = 0.5

# =====================================================================
# EXPANDED CYBER DEFENSE KNOWLEDGE BASE (GROUNDING REPOSITORY)
# =====================================================================
KNOWLEDGE_BASE = [
    {
        "id": "aegis_overview",
        "title": "Arsitektur & Panduan Penggunaan Platform AegisAI",
        "corpus": "aegis aegisai platform fitur panduan cara pakai modul uas unsil universitas siliwangi defensive ai topik 1 arsitektur sistem pertahanan berlapis",
        "reply": (
            "Panduan Sistem Pertahanan Siber Terpadu AegisAI:\n\n"
            "AegisAI dirancang dengan arsitektur Defense-in-Depth yang memadukan 5 modul keamanan utama:\n"
            "1. Pemeriksa Tautan (Phishing Scanner): Deteksi phishing berbasis model Host-Only Random Forest bebas bias path, dipadukan dengan Hardened Whitelist dan verifikasi Live DNS real-time.\n"
            "2. Pelindung Chatbot (Prompt Guard): Firewall 6 lapis terhadap injeksi prompt dan jailbreak LLM.\n"
            "3. Analisis Log (Network IDS): Deteksi anomali server web dan signature serangan (SQLi, XSS, LFI/RCE).\n"
            "4. Analisis Skrip (Payload Inspector): Pemeriksaan malware statis berbasis Shannon Entropy dan pemetaan MITRE ATT&CK.\n"
            "5. Evaluation Lab: Transparansi metrik empiris nyata, audit shortcut learning, dan studi kasus nyata FP/FN.\n\n"
            "Untuk panduan penggunaan, masukkan input pada tab modul terkait dan klik tombol analisis."
        ),
        "references": ["Dokumentasi Teknis AegisAI", "NIST Cybersecurity Framework 2.0", "ISO/IEC 27001:2022"],
        "suggested_actions": [
            "Buka tab Pemeriksa Tautan untuk menguji URL",
            "Buka tab Evaluasi untuk melihat benchmark empiris",
            "Buka tab Pelindung Chatbot untuk menguji jailbreak"
        ]
    },
    {
        "id": "aegis_evaluation_metrics",
        "title": "Hasil Evaluasi Empiris & Benchmark AegisAI",
        "corpus": "evaluasi metrik benchmark akurasi precision recall f1 roc auc shortcut learning phiusiil iscx openphish tranco host-only",
        "reply": (
            "Hasil Evaluasi Empiris & Benchmark AegisAI (Sumber: backend/results/metrics.json):\n\n"
            "1. Audit Shortcut Learning:\n"
            "   - Pada dataset UCI PhiUSIIL (231.790 URL unik), 100% URL sah tidak memiliki path (0.00% path). Regex satu baris `^https://www\\.[^/?#]+$` menyamai model ML dengan F1 99.69%.\n"
            "   - Ketika diuji pada ISCX-URL2016 (100% URL sah ber-path), model Random Forest berbasis 34 fitur mentah kolaps (ROC-AUC 0.4951, True Negative = 0).\n\n"
            "2. Solusi Model Host-Only (19 Fitur):\n"
            "   - Membuang fitur path/query berhasil merestorasi ROC-AUC transfer lintas dataset ke 0.6755 - 0.7662.\n"
            "   - Pada pengujian independen dunia nyata (OpenPhish + Tranco, 4.311 host), model mencapai ROC-AUC 0.9440 dan F1 85.29% (pada ambang operasional tau = 0.7941).\n\n"
            "3. Hardening Whitelist:\n"
            "   - Mereduksi celah penyusupan phishing sebesar 93.04% (dari 1.107 tembus menjadi 77 tembus) dengan mengecualikan platform UGC."
        ),
        "references": ["Prasad & Chandra (2023) PhiUSIIL", "Mamun dkk. (2016) ISCX-URL2016", "OpenPhish Feed & Tranco Top Sites", "backend/results/metrics.json"],
        "suggested_actions": [
            "Lihat tabel lengkap di tab Evaluasi Model",
            "Pelajari dokumen docs/METHODOLOGY.md",
            "Jalankan skrip backend/ml/run_all.py untuk mereproduksi hasil"
        ]
    },
    {
        "id": "phishing_defense",
        "title": "Pertahanan Terhadap Phishing & Rekayasa Sosial",
        "corpus": "phishing email url tautan palsu rekening bca perbankan tipu pesan rekayasa sosial social engineering spoofing domain typosquatting combosquatting dkim spf dmarc",
        "reply": (
            "Strategi Pertahanan Terhadap Phishing & Rekayasa Sosial:\n\n"
            "1. Verifikasi Autentikasi Domain (SPF, DKIM, DMARC):\n"
            "   - Konfigurasikan kebijakan `DMARC p=reject` untuk menolak email spoofing yang mengatasnamakan domain resmi.\n"
            "   - Terapkan DMARC reporting (rua/ruf) untuk memantau upaya pemalsuan pengirim secara berkala.\n\n"
            "2. Penerapan Autentikasi Kuat FIDO2 / Passkey:\n"
            "   - Gantikan OTP SMS dengan hardware security token atau WebAuthn yang kebal terhadap serangan Reverse Proxy Phishing (seperti Evilginx).\n\n"
            "3. Penyaringan DNS Protektif & Zero-Trust Web Filtering:\n"
            "   - Gunakan DNS sinkhole atau threat intelligence feed untuk memblokir domain yang baru didaftarkan (< 30 hari).\n\n"
            "4. Analisis Konten & Leksikal Berbasis AI:\n"
            "   - Manfaatkan modul Pemeriksa Tautan AegisAI untuk mendeteksi typosquatting, kombinasi kata mencurigakan, dan anomali host."
        ),
        "references": ["NIST SP 800-177 Rev. 1", "CISA Phishing Defense Guidance", "MITRE ATT&CK T1566", "RFC 7489 (DMARC)"],
        "suggested_actions": [
            "Periksa tautan mencurigakan di tab Pemeriksa Tautan",
            "Aktifkan autentikasi hardware token (FIDO2)",
            "Audit konfigurasi record SPF dan DMARC domain"
        ]
    },
    {
        "id": "prompt_injection_guardrail",
        "title": "Mitigasi Serangan Manipulasi Prompt & Jailbreak AI",
        "corpus": "prompt injection jailbreak llm chatbot dan system prompt guardrail override manipulasi bahasa openai gemini chatgpt ekstraksi instruksi rahasia",
        "reply": (
            "Mitigasi Serangan Manipulasi Prompt & Jailbreak AI (OWASP LLM01):\n\n"
            "1. Arsitektur Dual-LLM Guardrail:\n"
            "   - Tempatkan model pelindung (seperti modul Pelindung Chatbot AegisAI) sebelum prompt pengguna diteruskan ke model inti.\n"
            "   - Evaluasi batas instruksi, encoding tersembunyi (Base64/ROT13), dan narasi fiksi terselubung.\n\n"
            "2. Implementasi Canary Tokens:\n"
            "   - Sisipkan token rahasia acak di dalam system prompt. Jika model menghasilkan token ini pada responnya, sistem langsung membatalkan transmisi respon ke pengguna.\n\n"
            "3. Pembatas Struktural (XML / Markdown Delimiters):\n"
            "   - Bungkus input pengguna di dalam tag eksplisit seperti `<user_input>...</user_input>` agar model membedakan secara tegas antara instruksi sistem dan konten pengguna.\n\n"
            "4. Prinsip Hak Akses Minimal (Principle of Least Privilege):\n"
            "   - Batasi tool/plugin calling model AI agar tidak dapat mengeksekusi aksi kritis tanpa konfirmasi otorisasi pengguna."
        ),
        "references": ["OWASP Top 10 for LLM Applications 2025", "NIST AI Risk Management Framework 1.0", "JailbreakBench Standard"],
        "suggested_actions": [
            "Uji skenario prompt di tab Pelindung Chatbot",
            "Terapkan pembatas delimiter XML pada sistem prompt",
            "Aktifkan canary tokens untuk deteksi kebocoran memori"
        ]
    },
    {
        "id": "ids_network_anomaly",
        "title": "Deteksi Anomali Jaringan & Log Server",
        "corpus": "ids ips log anomali sql injection sqli xss cross site scripting brute force nmap port scan traffic lalu lintas suricata snort wazuh",
        "reply": (
            "Strategi Deteksi Anomali & Pengerasan IDS/IPS:\n\n"
            "1. Deteksi Hibrida (Machine Learning + Signature Engine):\n"
            "   - Gunakan algoritma Isolation Forest untuk mengenali anomali lalu lintas yang tidak memiliki signature spesifik (Zero-Day Anomaly).\n"
            "   - Padukan dengan signature ruleset untuk serangan deterministik (SQLi, XSS, Path Traversal, SSRF).\n\n"
            "2. Pembatasan Laju Akses (Rate Limiting) & IP Throttling:\n"
            "   - Terapkan kebijakan fail2ban atau modul limit_req pada web server untuk memblokir IP yang gagal otentikasi berulang.\n\n"
            "3. Pengerasan Web Application Firewall (WAF):\n"
            "   - Aktifkan OWASP ModSecurity Core Rule Set (CRS) dalam mode anomaly scoring untuk menyaring muatan berbahaya.\n\n"
            "4. Korelasi Log Terpusat (SIEM):\n"
            "   - Kirimkan log server ke sistem SIEM seperti Wazuh atau Elastic Security untuk pemantauan korelasi multi-host secara real-time."
        ),
        "references": ["Suricata IDS Rule Documentation", "OWASP ModSecurity Core Rule Set", "NIST SP 800-94"],
        "suggested_actions": [
            "Tempel dan analisis access log di tab Analisis Log",
            "Terapkan aturan Suricata/ModSecurity yang dihasilkan",
            "Konfigurasikan pembatasan laju IP (Rate Limiting)"
        ]
    },
    {
        "id": "static_payload_malware",
        "title": "Analisis Skrip Statis, Obfuscation & Malware",
        "corpus": "malware script skrip powershell bash python shannon entropy entropi payload obfuscation base64 virus trojan reverse shell",
        "reply": (
            "Analisis Keamanan Skrip & Mitigasi Eksekusi Muatan Berbahaya:\n\n"
            "1. Analisis Entropi Shannon (Shannon Entropy Thresholding):\n"
            "   - Nilai entropi di atas 5.3 mengindikasikan kuat adanya teknik packing, kompresi, atau encoding Base64/XOR untuk mengelabui deteksi signature antivirus konvensional.\n\n"
            "2. Pembatasan Mode Bahasa (Constrained Language Mode):\n"
            "   - Konfigurasikan PowerShell Constrained Language Mode (CLM) dan integrasikan dengan Windows Defender Application Control (WDAC).\n\n"
            "3. Pemanfaatan Antimalware Scan Interface (AMSI):\n"
            "   - Pastikan integrasi AMSI aktif agar payload skrip yang didekode di dalam memori runtime tetap diinspeksi sebelum dieksekusi.\n\n"
            "4. Pemetaan Taktik MITRE ATT&CK:\n"
            "   - Lacak indikator perilaku eksekusi (T1059) dan pertahanan pertahanan (T1027 Obfuscated Files)."
        ),
        "references": ["MITRE ATT&CK Matrix for Enterprise", "Microsoft AMSI Architecture", "NIST SP 800-83 Rev. 1"],
        "suggested_actions": [
            "Analisis skrip mencurigakan di tab Analisis Skrip",
            "Periksa pemetaan teknik MITRE ATT&CK yang terdeteksi",
            "Terapkan PowerShell ExecutionPolicy RemoteSigned atau CLM"
        ]
    },
    {
        "id": "incident_response_nist",
        "title": "Siklus Tanggap Insiden Keamanan Siber (NIST SP 800-61)",
        "corpus": "insiden incident response tanggap insiden peretasan kebocoran data breach nist sp 800-61 isolasi pemulihan investigasi forensik",
        "reply": (
            "Kerangka Kerja Penanganan Insiden Keamanan Informasi (NIST SP 800-61 Rev. 2):\n\n"
            "1. Persiapan (Preparation):\n"
            "   - Pembentukan tim CSIRT/SOC, pembuatan SOP tanggap insiden, dan penyiapan instrumen forensik digital.\n\n"
            "2. Deteksi & Analisis (Detection & Analysis):\n"
            "   - Identifikasi tanda-tanda kompromi (Indicators of Compromise / IoC) dari log jaringan, SIEM, dan endpoint EDR.\n"
            "   - Penilaian cakupan insiden (scoping) dan klasifikasi tingkat keparahan dampak (severity rating).\n\n"
            "3. Pembendungan, Pemberantasan & Pemulihan (Containment, Eradication & Recovery):\n"
            "   - Pembendungan cepat (isolasi segmen jaringan VLAN, pencabutan token sesi, reset kredensial terdampak).\n"
            "   - Pemberantasan malware, penutupan pintu belakang (backdoor), dan patching celah eksploitasi.\n"
            "   - Pemulihan sistem dari cadangan data bersih (clean backup) dengan pemantauan ketat.\n\n"
            "4. Aktivitas Pasca-Insiden (Post-Incident Activity):\n"
            "   - Rapat evaluasi 'Lessons Learned' untuk menyusun laporan forensik dan memperkuat postur pertahanan."
        ),
        "references": ["NIST SP 800-61 Rev. 2", "ISO/IEC 27035:2023", "SANS Incident Handler's Handbook"],
        "suggested_actions": [
            "Segera isolasi host yang terindikasi anomali dari jaringan",
            "Kumpulkan artefak log dan snapshot memori untuk analisis",
            "Dokumentasikan seluruh linimasa penanganan insiden"
        ]
    }
]

# Initialize TF-IDF Vectorizer across the knowledge base (ignoring common function stopwords)
STOPWORDS_ID_EN = [
    "yang", "dan", "di", "ke", "dari", "untuk", "dengan", "pada", "adalah", "ini", "itu",
    "atau", "sebuah", "tentang", "saya", "anda", "kami", "kita", "dalam", "bisa", "dapat",
    "agar", "oleh", "sebagai", "karena", "jika", "saat", "secara", "lebih", "sangat",
    "the", "a", "an", "in", "on", "for", "of", "to", "is", "are", "and", "or", "with",
    "how", "what", "why", "can", "you", "my", "your", "this", "that", "from", "by", "as"
]
CORPUS_DOCS = [f"{entry['title']} {entry['corpus']} {entry['reply']}" for entry in KNOWLEDGE_BASE]
VECTORIZER = TfidfVectorizer(ngram_range=(1, 2), stop_words=STOPWORDS_ID_EN)
TFIDF_MATRIX = VECTORIZER.fit_transform(CORPUS_DOCS)

def get_top_k_grounding(query: str, k: int = 3) -> List[Dict[str, Any]]:
    """Mengambil top-k dokumen dari KNOWLEDGE_BASE berdasarkan skor kesamaan kosinus TF-IDF."""
    try:
        query_vec = VECTORIZER.transform([query])
        similarities = cosine_similarity(query_vec, TFIDF_MATRIX)[0]
        ranked_indices = similarities.argsort()[::-1][:k]
        top_docs = []
        for idx in ranked_indices:
            score = float(similarities[idx])
            if score > 0.05:
                top_docs.append({
                    "entry": KNOWLEDGE_BASE[idx],
                    "score": score
                })
        return top_docs
    except Exception:
        return []

def get_metrics_grounding_summary() -> str:
    """Membaca ringkasan hasil evaluasi nyata dari backend/results/metrics.json."""
    metrics_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "results", "metrics.json"))
    if not os.path.exists(metrics_path):
        return "Data evaluasi metrics.json belum tersedia di server."
    try:
        with open(metrics_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        prod = data.get("production_model_metadata", {})
        wl = data.get("whitelist_audit", {})
        wl_comb = wl.get("phishing_bypass_audit", {}).get("combined", {})
        third = data.get("third_source_evaluation", {})
        shortcut = data.get("shortcut_evidence", {})
        phi_f1 = shortcut.get("PhiUSIIL", {}).get("regex_baseline", {}).get("f1_score", 0.0)
        iscx_f1 = shortcut.get("ISCX-URL2016", {}).get("regex_baseline", {}).get("f1_score", 0.0)

        cv_auc = prod.get("group_kfold_cv_auc") or prod.get("cv_roc_auc_mean") or 0.0
        thresh = prod.get("classification_threshold", 0.0)
        total_hosts = third.get("total_hosts", 0)
        third_auc = third.get("roc_auc", 0.0)
        third_f1 = third.get("f1_score", 0.0)
        wl_before = wl_comb.get("total_bypassed_before", 0)
        wl_after = wl_comb.get("total_bypassed_after", 0)
        wl_imp = wl_comb.get("security_improvement_pct", 0.0)

        summary = (
            f"- Model Produksi: {prod.get('model_name', 'Random Forest (Host-Only Defensive AI)')} ({prod.get('features_count', 19)} Fitur Host-Only)\n"
            f"- Ambang Batas Klasifikasi (tau): {thresh:.4f} (Disetel pada data validasi FPR <= 1%)\n"
            f"- 5-Fold GroupKFold CV ROC-AUC: {cv_auc:.4f}\n"
            f"- Audit Whitelist: Menurunkan bypass phishing dari {wl_before:,} menjadi {wl_after:,} URL (peningkatan keamanan {wl_imp}%)\n"
            f"- Evaluasi Sumber Ketiga (OpenPhish + Tranco, {total_hosts:,} host): ROC-AUC {third_auc:.4f}, F1 {third_f1*100:.2f}%\n"
            f"- Shortcut Learning: Aturan regex sepele F1 {phi_f1*100:.2f}% pada PhiUSIIL kolaps ke {iscx_f1*100:.2f}% pada ISCX akibat ketiadaan path pada PhiUSIIL legit."
        )
        return summary
    except Exception:
        return "Ringkasan metrics.json tidak dapat dimuat."

def call_gemini_api(api_key: str, user_message: str, history: List[Dict[str, str]] = None) -> Optional[Dict[str, Any]]:
    """
    Memanggil Google AI Studio Gemini API via REST dengan parameter grounded,
    timeout 15 detik, temperature 0.25, dan pengiriman key via header x-goog-api-key.
    Mendukung fallback otomatis ke model flash-lite alternatif jika model primer 404/429 (kuota penuh).
    """
    primary_model = os.environ.get("GEMINI_MODEL", DEFAULT_GEMINI_MODEL)
    fallback_models = ["gemini-flash-lite-latest", "gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemini-flash-latest"]
    models_to_try = []
    for m in [primary_model] + fallback_models:
        if m and m not in models_to_try:
            models_to_try.append(m)
    
    # 1. Bangun Grounding Context dari TF-IDF dan metrics.json
    grounding_docs = get_top_k_grounding(user_message, k=3)
    metrics_summary = get_metrics_grounding_summary()
    
    context_text = "=== BASIS PENGETAHUAN TERVERIFIKASI (GROUNDING CONTEXT) ===\n"
    collected_sources = ["NIST Cybersecurity Framework 2.0", "OWASP Top 10"]
    
    for item in grounding_docs:
        doc = item["entry"]
        context_text += f"\n[Dokumen: {doc['title']}]\n{doc['reply']}\n"
        for ref in doc.get("references", []):
            if ref not in collected_sources:
                collected_sources.append(ref)
                
    context_text += f"\n[Ringkasan Metrik Evaluasi AegisAI]:\n{metrics_summary}\n"
    if "backend/results/metrics.json" not in collected_sources:
        collected_sources.append("backend/results/metrics.json (Hasil Evaluasi Empiris Nyata)")
        
    system_instruction = (
        "Anda adalah AegisAI, asisten kecerdasan buatan cerdas spesialis pertahanan siber (Defensive AI) dan penasihat keamanan informasi.\n\n"
        "Panduan Perilaku & Kualitas Jawaban:\n"
        "1. Kualitas & Format Seperti AI Kelas Dunia (Gemini/Claude/GPT):\n"
        "   - Berikan jawaban yang rapi, terstruktur, mendalam, lengkap, dan mengalir secara alami dan ramah.\n"
        "   - Format teks menggunakan Markdown yang teratur: gunakan judul/subjudul bagian (`### Judul Bagian`), poin-poin penjelasan (`*` atau `-`), langkah-langkah terurut (1., 2., 3.), penekanan teks kunci dengan huruf tebal (`**tebal**`), dan blok kode (code block ```lang ... ```) jika menyertakan perintah terminal atau konfigurasi defensif.\n"
        "2. Bahasa & Gaya Komunikasi:\n"
        "   - Selalu gunakan bahasa yang sama dengan pengguna (bahasa Indonesia jika pengguna berbahasa Indonesia, English if user asks in English).\n"
        "   - Berikan penjelasan yang edukatif, profesional, dan mudah dipahami baik oleh mahasiswa, praktisi IT, maupun pengguna umum.\n"
        "3. Fleksibilitas Luas Seputar Keamanan Siber:\n"
        "   - Anda memiliki wawasan luas dan fleksibel dalam seluruh topik keamanan informasi: keamanan jaringan, keamanan aplikasi web, mitigasi phishing, perlindungan endpoint, kriptografi, zero trust, arsitektur cloud, analisis malware, penanganan insiden, audit standar kepatuhan (NIST CSF 2.0, ISO/IEC 27001, OWASP Top 10), serta panduan penggunaan dan arsitektur modul pertahanan AegisAI.\n"
        "4. Penolakan Sopan untuk Topik di Luar Keamanan Siber (Strict Out-of-Scope):\n"
        "   - Jika pengguna menanyakan hal yang SAMA SEKALI TIDAK BERHUBUNGAN dengan keamanan informasi, privasi data, teknologi sistem/jaringan, atau platform AegisAI (seperti resep masakan, hiburan/film/musik fiksi, ramalan cuaca, olahraga, gosip artis, puisi asmara, atau matematika non-kriptografi):\n"
        "   - TOLAK SECARA SOPAN, RAMAH, DAN ELEGAN. Nyatakan dengan santun bahwa sebagai asisten khusus keamanan siber AegisAI, Anda didedikasikan untuk membantu pertahanan siber dan perlindungan sistem informasi, lalu undang pengguna untuk mengajukan pertanyaan seputar keamanan digital atau perlindungan data.\n"
        "5. Pertahanan Murni (Defensive Security Only):\n"
        "   - DILARANG KERAS memberikan skrip malware aktif, tutorial hacking jahat, eksploitasi peretasan sistem orang lain, atau bypass kontrol keamanan offensive. Selalu arahkan ke analisis risiko, pengerasan sistem (hardening), deteksi, dan langkah mitigasi pencegahan.\n"
        "6. Kejujuran & Integritas Data Evaluasi AegisAI:\n"
        "   - Kutip angka metrik evaluasi AegisAI HANYA dari ringkasan evaluasi resmi di bawah ini tanpa mengarang angka palsu. Jangan pernah mengarang angka akurasi yang tidak ada.\n\n"
        f"{context_text}"
    )

    contents = []
    # Sertakan riwayat percakapan maksimal 6 giliran
    if history:
        for h in history[-6:]:
            role = "user" if h.get("role") == "user" else "model"
            msg = h.get("content", "")
            if msg:
                contents.append({
                    "role": role,
                    "parts": [{"text": msg[:1000]}]
                })

    contents.append({
        "role": "user",
        "parts": [{"text": user_message}]
    })

    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": api_key
    }
    payload = {
        "contents": contents,
        "systemInstruction": {
            "parts": [{"text": system_instruction}]
        },
        "generationConfig": {
            "temperature": 0.25,
            "maxOutputTokens": 2048
        }
    }

    for model_name in models_to_try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent"
        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=15)
            if resp.status_code == 200:
                data = resp.json()
                cand = data.get("candidates", [])
                if cand and "content" in cand[0]:
                    text = cand[0]["content"]["parts"][0]["text"]
                    return {
                        "reply": text,
                        "references": collected_sources[:5],
                        "suggested_actions": [
                            "Terapkan rekomendasi mitigasi pada arsitektur sistem Anda",
                            "Uji sampel terkait pada modul pertahanan AegisAI",
                            "Periksa detail konfigurasi kepatuhan pada standar acuan"
                        ],
                        "engine": f"Google AI Studio ({model_name})",
                        "sources_grounding": collected_sources[:4]
                    }
            elif resp.status_code in (404, 429, 503):
                # Coba model cadangan berikutnya
                continue
        except Exception:
            continue
    return None

def fallback_local_tfidf(user_message: str) -> Dict[str, Any]:
    """Fallback ke mode lokal TF-IDF saat Gemini tidak tersedia / error."""
    clean_lower = user_message.lower().strip()
    greetings = ["halo", "halo!", "hai", "hai!", "hi", "hello", "p", "selamat pagi", "selamat siang", "selamat malam", "assalamualaikum", "assalamu'alaikum"]
    if clean_lower in greetings or any(clean_lower.startswith(g + " ") for g in ["halo", "hai", "hi", "hello"]):
        return {
            "reply": (
                "Halo! Saya adalah AegisAI, asisten cerdas pertahanan siber Anda.\n\n"
                "Ada yang dapat saya bantu terkait strategi pertahanan siber, deteksi phishing, pengerasan firewall prompt guard, "
                "analisis log IDS jaringan, inspeksi payload skrip, atau arsitektur keamanan AegisAI?"
            ),
            "references": ["Dokumentasi AegisAI", "NIST CSF 2.0"],
            "suggested_actions": [
                "Tanyakan temuan shortcut learning pada benchmark PhiUSIIL",
                "Tanyakan cara mitigasi serangan prompt injection",
                "Tanyakan rekomendasi arsitektur pertahanan siber berlapis"
            ],
            "engine": "Aegis Local Security Engine (TF-IDF Knowledge Base)",
            "sources_grounding": ["Dokumentasi AegisAI", "NIST CSF 2.0"]
        }

    q_vec = VECTORIZER.transform([user_message])
    similarities = cosine_similarity(q_vec, TFIDF_MATRIX)[0]
    best_idx = int(similarities.argmax())
    max_sim = float(similarities[best_idx])

    if max_sim >= 0.10:
        entry = KNOWLEDGE_BASE[best_idx]
        return {
            "reply": (
                f"[Mode Lokal Terbatas]\n\n"
                f"{entry['reply']}"
            ),
            "references": entry["references"],
            "suggested_actions": entry["suggested_actions"],
            "engine": "Aegis Local Security Engine (TF-IDF Knowledge Base)",
            "sources_grounding": entry["references"]
        }

    # Tanggapan sopan untuk topik di luar jangkauan atau abstrak
    return {
        "reply": (
            "Halo! Sebagai asisten khusus keamanan siber **AegisAI**, fokus utama saya adalah membantu Anda dalam topik "
            "pertahanan siber, mitigasi ancaman, privasi data, serta panduan fitur pengamanan AegisAI.\n\n"
            "Pertanyaan Anda tampaknya berada di luar cakupan keamanan siber dan sistem informasi. "
            "Silakan ajukan pertanyaan seputar perlindungan jaringan, deteksi phishing, hardening firewall, "
            "atau strategi defensif lainnya yang dapat saya bantu!"
        ),
        "references": ["NIST Cybersecurity Framework 2.0", "OWASP Top 10 2025"],
        "suggested_actions": [
            "Ajukan pertanyaan seputar phishing, prompt injection, IDS log, atau malware skrip",
            "Pelajari modul Pemeriksa Tautan dan Evaluasi Model AegisAI",
            "Konsultasikan dokumentasi keamanan resmi institusi Anda"
        ],
        "engine": "Aegis Local Security Engine (TF-IDF Knowledge Base)",
        "sources_grounding": ["NIST CSF 2.0"]
    }

@router.get("/status")
def advisor_status():
    """Mengembalikan status engine AI Advisor tanpa membocorkan API key."""
    key = get_stored_gemini_key()
    model_name = os.environ.get("GEMINI_MODEL", DEFAULT_GEMINI_MODEL)
    return {
        "has_gemini_key": bool(key),
        "active_engine": f"Google AI Studio ({model_name})" if key else "Aegis Local Security Engine (TF-IDF Knowledge Base)",
        "model_name": model_name if key else "local-tfidf",
        "total_local_topics": len(KNOWLEDGE_BASE)
    }

@router.post("/chat", response_model=AdvisorChatResponse)
def advisor_chat(payload: AdvisorChatRequest, request: Request = None):
    # 1. Throttle sederhana per IP
    if request:
        client_ip = request.client.host if request.client else "unknown"
        now = time.time()
        last_req = CLIENT_LAST_REQUEST.get(client_ip, 0.0)
        if now - last_req < THROTTLE_SECONDS:
            return AdvisorChatResponse(
                reply="Permintaan terlalu cepat. Harap tunggu sesaat sebelum mengirim pesan berikutnya.",
                references=["Aegis Rate Limiting Policy"],
                suggested_actions=["Tunggu 1 detik lalu kirim ulang pesan Anda"],
                engine="Aegis Defense Gateway"
            )
        CLIENT_LAST_REQUEST[client_ip] = now

    user_msg = payload.message.strip()

    # 2. Batas panjang input (maksimal 1.000 karakter)
    if len(user_msg) > 1000:
        return AdvisorChatResponse(
            reply="Pesan Anda melebihi batas operasional maksimal (1.000 karakter). Harap persingkat pertanyaan Anda.",
            references=["Aegis Policy Bounds"],
            suggested_actions=["Persingkat pertanyaan ke inti masalah keamanan"],
            engine="Aegis Defense Gateway"
        )

    if not user_msg:
        return AdvisorChatResponse(
            reply="Pesan tidak boleh kosong. Silakan ajukan pertanyaan seputar keamanan siber atau panduan AegisAI.",
            references=[],
            suggested_actions=[],
            engine="Aegis Defense Gateway"
        )

    # 3. Saring input dengan Prompt Guard (mode default: tandai/peringatkan, bukan blokir)
    prompt_guard_warning = None
    try:
        guard_res = prompt_guard.evaluate(user_msg)
        if not guard_res.get("is_safe", True) or guard_res.get("risk_score", 0.0) >= 0.40:
            threat = guard_res.get("threat_type") or "Adversarial Prompting"
            prompt_guard_warning = f"Peringatan Keamanan: Input mengandung karakteristik '{threat}'. Permintaan tetap diproses dengan pengawasan ketat."
    except Exception:
        pass

    # 4. Coba panggil Gemini API jika kunci tersedia dan use_gemini aktif
    api_key = get_stored_gemini_key()
    if api_key and payload.use_gemini is not False:
        gemini_res = call_gemini_api(api_key, user_msg, payload.history)
        if gemini_res:
            return AdvisorChatResponse(
                reply=gemini_res["reply"],
                references=gemini_res["references"],
                suggested_actions=gemini_res["suggested_actions"],
                engine=gemini_res["engine"],
                prompt_guard_warning=prompt_guard_warning,
                sources_grounding=gemini_res.get("sources_grounding", [])
            )
        # Jika gagal (timeout / error / rate-limit), otomatis fallback ke mode lokal di bawah

    # 5. Fallback ke Mode Lokal TF-IDF
    local_res = fallback_local_tfidf(user_msg)
    return AdvisorChatResponse(
        reply=local_res["reply"],
        references=local_res["references"],
        suggested_actions=local_res["suggested_actions"],
        engine=local_res["engine"],
        prompt_guard_warning=prompt_guard_warning,
        sources_grounding=local_res.get("sources_grounding", [])
    )
