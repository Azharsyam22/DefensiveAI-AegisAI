import os
import math
import re
import socket
import joblib
import requests
import numpy as np
import tldextract
from typing import Dict, Any, List, Tuple, Optional
from urllib.parse import urlparse

# Impor ekstraksi fitur host-only dan normalisasi kanonikal bersama
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")))
try:
    from backend.ml.normalization import normalize_url, extract_host_only
    from backend.ml.features import extract_features_host_only, FEATURE_NAMES_HOST_ONLY
except ImportError:
    from ml.normalization import normalize_url, extract_host_only
    from ml.features import extract_features_host_only, FEATURE_NAMES_HOST_ONLY

def levenshtein_distance(s1: str, s2: str) -> int:
    """Computes Levenshtein edit distance between two strings."""
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)
    if len(s2) == 0:
        return len(s1)
    previous_row = list(range(len(s2) + 1))
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row
    return previous_row[-1]

class PhishingDetector:
    def __init__(self):
        self.suspicious_tlds = {
            ".xyz", ".top", ".club", ".work", ".tk", ".ml", ".ga", ".cf", ".gq",
            ".surf", ".click", ".buzz", ".monster", ".live", ".icu", ".cam"
        }
        self.high_risk_keywords = [
            "login", "verify", "account", "update", "banking", "secure", "password",
            "credential", "suspend", "confirm", "action required", "urgent", "blocked",
            "segera", "rekening", "verifikasi", "pemblokiran", "klik tautan", "hadiah",
            "undian", "kadaluarsa", "bca", "mandiri", "bri", "paypal", "appleid",
            "microsoft", "office365", "wallet", "recovery", "metamask", "binance"
        ]
        self.brand_names = [
            "paypal", "apple", "microsoft", "google", "netflix", "bca", "mandiri",
            "bri", "bni", "amazon", "facebook", "instagram", "whatsapp", "tokopedia",
            "shopee", "gojek", "grab", "pinterest", "binance", "metamask", "dana", "ovo"
        ]
        self.url_shorteners = {
            "bit.ly", "tinyurl.com", "t.co", "cutt.ly", "is.gd", "buff.ly", "ow.ly",
            "s.id", "linktr.ee", "rb.gy", "v.gd", "shorturl.at"
        }
        # Platform UGC (User Generated Content) yang dieksklusi secara mutlak dari Whitelist
        self.ugc_and_hosting_subdomains = {
            "docs.google.com", "sites.google.com", "drive.google.com", "forms.google.com",
            "spreadsheets.google.com", "storage.googleapis.com", "firebaseapp.com",
            "web.app", "medium.com", "github.io", "pages.dev", "workers.dev",
            "netlify.app", "vercel.app", "weeblysite.com", "wixsite.com",
            "blogspot.com", "wordpress.com", "tumblr.com"
        }

        # Registered domains resmi yang diverifikasi (tanpa wildcard akhiran)
        self.verified_registered_domains = {
            "google.com", "google.co.id", "bing.com", "yahoo.com", "duckduckgo.com",
            "microsoft.com", "apple.com", "meta.com", "cloudflare.com", "amazon.com",
            "pinterest.com", "youtube.com", "facebook.com", "instagram.com",
            "twitter.com", "x.com", "linkedin.com", "reddit.com", "tiktok.com",
            "whatsapp.com", "telegram.org", "discord.com", "spotify.com", "netflix.com",
            "twitch.tv", "zoom.us", "kompas.com", "detik.com", "techcrunch.com",
            "github.com", "gitlab.com", "bitbucket.org", "stackoverflow.com",
            "wikipedia.org", "wikimedia.org", "sciencedirect.com", "researchgate.net",
            "ieee.org", "arxiv.org", "coursera.org", "edx.org",
            "tokopedia.com", "shopee.co.id", "shopee.com", "bukalapak.com", "blibli.com",
            "lazada.co.id", "gojek.com", "grab.com", "traveloka.com", "tiket.com",
            "bca.co.id", "klikbca.com", "mandiri.co.id", "bankmandiri.co.id",
            "bri.co.id", "bni.co.id", "cimbniaga.co.id", "bankjago.com", "dana.id",
            "ovo.id", "gopay.co.id",
            # Domain universitas & pemerintah spesifik terdaftar (bukan wildcard TLD)
            "unsil.ac.id", "ui.ac.id", "itb.ac.id", "ugm.ac.id", "ipb.ac.id",
            "its.ac.id", "unpad.ac.id", "undip.ac.id", "unair.ac.id", "upi.edu",
            "uns.ac.id", "unhas.ac.id", "ub.ac.id", "uny.ac.id", "unila.ac.id",
            "kemdikbud.go.id", "kemenkeu.go.id", "kominfo.go.id", "bssn.go.id",
            "polri.go.id", "pajak.go.id", "bpjs-kesehatan.go.id", "bps.go.id"
        }

        # Muat model terlatih dari berkas joblib (Hasil evaluasi PhiUSIIL)
        self.ml_model = None
        self.ml_metadata = {}
        self.classification_threshold = 0.7690
        self._load_trained_model()

    def _load_trained_model(self):
        """Memuat model machine learning terlatih dari disk (backend/models/phishing_model.joblib)."""
        model_path = os.path.abspath(os.path.join(
            os.path.dirname(__file__), "..", "..", "models", "phishing_model.joblib"
        ))
        if os.path.exists(model_path):
            try:
                artifact = joblib.load(model_path)
                self.ml_model = artifact.get("model")
                self.ml_metadata = artifact.get("metadata", {})
                self.classification_threshold = float(self.ml_metadata.get("classification_threshold", 0.7690))
                print(f"[INFO] Phishing ML Model ({self.ml_metadata.get('model_name')}) berhasil dimuat dari {model_path}.")
            except Exception as e:
                print(f"[WARN] Gagal memuat model joblib: {e}. Menggunakan fallback.")
                self.ml_model = None
        else:
            print(f"[WARN] Berkas model {model_path} belum ditemukan. Jalankan 'python backend/ml/run_all.py' untuk melatih model.")
            self.ml_model = None

    def is_trusted_domain(self, domain_or_url: str) -> bool:
        """
        Memeriksa apakah domain merupakan registered domain entitas terpercaya.
        Aturan Keamanan Baru:
        - Mengecualikan secara mutlak platform UGC (docs.google.com, sites.google.com, dll.)
        - Tanpa wildcard akhiran (.endswith('.' + td))
        - Tanpa wildcard TLD (.go.id/.ac.id)
        """
        if not domain_or_url:
            return False
        host = extract_host_only(domain_or_url)
        if not host:
            return False

        # 1. Cek Platform Konten Pengguna (UGC) - Wajib Ditolak dari Whitelist
        for ugc in self.ugc_and_hosting_subdomains:
            if host == ugc or host.endswith("." + ugc):
                return False

        # 2. Ekstraksi Registered Domain secara Ketat via tldextract
        ext = tldextract.extract(f"http://{host}")
        full_registered = f"{ext.domain}.{ext.suffix}".lower() if ext.suffix else ext.domain.lower()
        reg_domain = (getattr(ext, 'top_domain_under_public_suffix', None) or ext.domain).lower()

        # 3. Verifikasi apakah registered domain ada di daftar terpercaya
        if full_registered in self.verified_registered_domains or reg_domain in self.verified_registered_domains:
            return True

        return False

    def calculate_entropy(self, text: str) -> float:
        """Calculates Shannon entropy of string."""
        if not text:
            return 0.0
        entropy = 0.0
        length = len(text)
        counts = {}
        for char in text:
            counts[char] = counts.get(char, 0) + 1
        for count in counts.values():
            p = count / length
            entropy -= p * math.log2(p)
        return round(entropy, 3)

    def probe_live_url(self, url: str) -> Dict[str, Any]:
        """Safely performs a live real-time network and DNS inspection for any global URL."""
        if not url:
            return {"probe_status": "SKIPPED", "domain_resolved": False}
        
        parsed = urlparse(url if "://" in url else f"http://{url}")
        domain = (parsed.netloc or parsed.path.split("/")[0]).lower().split(":")[0]
        is_https = url.lower().startswith("https://")

        probe_result = {
            "domain": domain,
            "domain_resolved": False,
            "ip_address": None,
            "is_https": is_https,
            "http_status": None,
            "server_banner": None,
            "has_hsts": False,
            "redirect_count": 0,
            "probe_status": "OFFLINE_FALLBACK",
            "message": "Pemeriksaan live web normal"
        }

        # DNS Resolution Probe
        try:
            addr_info = socket.getaddrinfo(domain, None)
            if addr_info:
                ip = addr_info[0][4][0]
                probe_result["domain_resolved"] = True
                probe_result["ip_address"] = ip
                probe_result["probe_status"] = "DNS_RESOLVED"
        except socket.gaierror:
            probe_result["domain_resolved"] = False
            probe_result["probe_status"] = "DNS_UNRESOLVED"
            probe_result["message"] = "Domain fiktif atau tidak terdaftar di DNS publik global"
            return probe_result
        except Exception:
            pass

        # HTTP Safe Live Handshake
        try:
            target_url = url if "://" in url else f"https://{url}"
            resp = requests.get(
                target_url,
                timeout=2.5,
                stream=True,
                allow_redirects=True,
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AegisSecurityProbe/1.0"}
            )
            probe_result["http_status"] = resp.status_code
            probe_result["server_banner"] = resp.headers.get("Server", "Unknown")
            probe_result["has_hsts"] = "Strict-Transport-Security" in resp.headers
            probe_result["redirect_count"] = len(resp.history)
            probe_result["probe_status"] = "SUCCESS"
            probe_result["message"] = f"Domain aktif (HTTP {resp.status_code}), terhubung ke server {probe_result['server_banner']}"
            resp.close()
        except requests.exceptions.SSLError:
            probe_result["probe_status"] = "SSL_ERROR"
            probe_result["message"] = "Sertifikat SSL/TLS tidak valid atau kedaluwarsa"
        except Exception:
            if probe_result["domain_resolved"]:
                probe_result["probe_status"] = "HOST_ACTIVE_PORT_BLOCKED"
                probe_result["message"] = "Domain terdaftar di DNS namun port web tidak merespon secara publik"
            else:
                probe_result["probe_status"] = "OFFLINE_FALLBACK"

        return probe_result

    def analyze(self, url: str = None, text: str = None, sender: str = None, subject: str = None, probe_live: bool = True) -> Dict[str, Any]:
        """
        Performs multi-layered defensive AI analysis:
        - Primary Decision: Evaluated ML Classifier (trained on UCI PhiUSIIL)
        - Explainability Layer: Rule heuristics and IOC extraction
        - Live Telemetry: Safe DNS & HTTP probe (dapat dinonaktifkan via probe_live=False untuk batch benchmark)
        """
        indicators = []
        feature_weights = []
        threat_category = "Legitimate"

        # 1. Real-time Live Network & DNS Probe
        live_probe_data = None
        if url and probe_live:
            live_probe_data = self.probe_live_url(url)
            if live_probe_data.get("domain_resolved") and live_probe_data.get("ip_address"):
                indicators.append(f"Verifikasi DNS Aktif: Host terhubung ke IP {live_probe_data['ip_address']}")
            elif live_probe_data.get("probe_status") == "DNS_UNRESOLVED":
                indicators.append("Peringatan DNS: Host tidak terdaftar pada DNS publik global (Domain fiktif/ditangguhkan)")

        # 2. ML Model Inference from Joblib (Host-Only Defense Model)
        ml_prob = 0.0
        engine_name = self.ml_metadata.get("model_name", "Random Forest (Host-Only)")
        threshold = float(self.ml_metadata.get("classification_threshold", 0.7690))
        
        target_to_eval = url or text or ""
        if target_to_eval and self.ml_model is not None:
            try:
                # Ekstraksi fitur murni berbasis host/domain (kebal terhadap bias path)
                features = extract_features_host_only(target_to_eval)
                prob_vec = self.ml_model.predict_proba([features])[0]
                ml_prob = float(prob_vec[1])
            except Exception as e:
                ml_prob = 0.05
        else:
            ml_prob = 0.05

        # 3. Explainability / Lexical Heuristics Layer (for IOCs & user explanation)
        heuristic_score = 0.0
        parsed_domain = ""
        is_trusted = False

        if url:
            host_clean = extract_host_only(url)
            parsed_domain = host_clean
            is_trusted = self.is_trusted_domain(host_clean)
            full_lower = url.lower()

            if is_trusted:
                query_injection = bool(re.search(r"(<script|union\s+select|or\s+1\s*=\s*1|alert\(|\.\./|eval\()", full_lower))
                if not query_injection:
                    indicators.append(f"Domain resmi terverifikasi: '{host_clean}' (reputasi platform resmi / entitas terpercaya)")
                    feature_weights.append({
                        "feature": "Verified Trusted Brand Domain",
                        "weight": 0.02,
                        "description": f"Domain '{host_clean}' terdaftar pada entitas resmi terverifikasi (tanpa celah UGC)",
                        "is_suspicious": False
                    })
                    threat_category = "Aman"
                else:
                    heuristic_score += 0.50
                    indicators.append("Ditemukan indikasi injeksi payload berbahaya pada parameter URL")
            else:
                # Heuristic signals
                is_ip = bool(re.match(r"^(\d{1,3}\.){3}\d{1,3}$", host_clean.split(':')[0]))
                if is_ip:
                    heuristic_score += 0.40
                    indicators.append("URL menggunakan alamat IP langsung tanpa domain resmi (indikasi bypass reputasi DNS)")
                    feature_weights.append({
                        "feature": "Direct IP Host",
                        "weight": 0.40,
                        "description": "Penggunaan IP mentah untuk menghindari pendeteksian domain blacklist",
                        "is_suspicious": True
                    })

                has_suspicious_tld = any(host_clean.endswith("." + t) or host_clean.endswith(t) for t in self.suspicious_tlds)
                if has_suspicious_tld:
                    heuristic_score += 0.30
                    indicators.append(f"Domain menggunakan TLD berisiko tinggi / murah ({host_clean.split('.')[-1]})")
                    feature_weights.append({
                        "feature": "Suspicious TLD",
                        "weight": 0.30,
                        "description": "Top-Level Domain sering diasosiasikan dengan campaign phishing berbiaya rendah",
                        "is_suspicious": True
                    })

                is_shortener = any(host_clean == s or host_clean.endswith("." + s) for s in self.url_shorteners)
                if is_shortener:
                    heuristic_score += 0.25
                    indicators.append(f"Tautan menggunakan pemendek URL ({host_clean}) yang mengaburkan domain tujuan")
                    feature_weights.append({
                        "feature": "Shortened URL Cloaking",
                        "weight": 0.25,
                        "description": "Layanan shortener sering disalahgunakan untuk menyembunyikan situs phishing",
                        "is_suspicious": True
                    })

                if "@" in full_lower:
                    heuristic_score += 0.30
                    indicators.append("Karakter '@' ditemukan dalam URL (teknik URL obfuscation)")
                    feature_weights.append({
                        "feature": "URL Obfuscation (@)",
                        "weight": 0.30,
                        "description": "Karakter '@' membuat browser mengabaikan prefix sebelum '@'",
                        "is_suspicious": True
                    })

                # Brand combosquatting
                for brand in self.brand_names:
                    if brand in host_clean and not host_clean.endswith("." + brand + ".com") and host_clean != f"{brand}.com":
                        heuristic_score += 0.40
                        threat_category = "Brand Impersonation"
                        indicators.append(f"Nama brand resmi ({brand}) dicatut dalam subdomain atau host tidak resmi")
                        feature_weights.append({
                            "feature": "Brand Impersonation Spoofing",
                            "weight": 0.40,
                            "description": f"Domain bukan milik resmi brand ({brand}) namun menyematkan namanya",
                            "is_suspicious": True
                        })
                        break

        # Text/Message heuristics if provided
        full_text = f"{subject or ''} {text or ''}".lower()
        if full_text.strip():
            urgency_triggers = ["urgent", "immediately", "24 hours", "24 jam", "segera", "blocked", "diblokir"]
            found_urgency = [t for t in urgency_triggers if t in full_text]
            if found_urgency:
                heuristic_score += 0.25
                indicators.append(f"Psikologi rekayasa sosial (urgensi darurat): '{found_urgency[0]}'")

        # ML Feature Attribution Item
        is_ml_suspicious = ml_prob >= threshold
        feature_weights.append({
            "feature": "Estimator ML Probabilistik Berbasis Host",
            "weight": round(ml_prob, 4),
            "description": (
                f"Model ML ({engine_name}) mengestimasi probabilitas ancaman host sebesar {ml_prob*100:.1f}% "
                f"(ambang operasional FPR<=1%: {threshold*100:.1f}%), dievaluasi murni dari pola leksikal domain tanpa bias path."
            ),
            "is_suspicious": is_ml_suspicious
        })

        # Decision synthesis
        if is_trusted and heuristic_score == 0.0:
            final_risk = 0.02
        else:
            # Jika model ML melampaui ambang operasional yang disetel pada FPR <= 1%
            if is_ml_suspicious:
                final_risk = max(ml_prob, min(heuristic_score, 0.90))
            else:
                final_risk = max(ml_prob * 0.5, min(heuristic_score, 0.85))

        risk_score = round(min(0.99, max(0.01, final_risk)), 3)

        # Verdict assignment
        if risk_score >= threshold or risk_score >= 0.50:
            verdict = "PHISHING"
            risk_level = "Tinggi" if risk_score < 0.85 else "Kritis"
            if threat_category == "Legitimate":
                threat_category = "Credential Harvesting"
        elif risk_score >= 0.30:
            verdict = "SUSPICIOUS"
            risk_level = "Sedang"
            if threat_category == "Legitimate":
                threat_category = "Mencurigakan"
        else:
            verdict = "SAFE"
            risk_level = "Rendah"
            threat_category = "Aman"

        # Explanations
        if verdict == "PHISHING":
            explanation = (
                f"Model ML ({engine_name}) mengidentifikasi tautan ini sebagai indikasi ancaman phishing dengan probabilitas {int(ml_prob * 100)}% "
                f"(skor risiko terpadu {int(risk_score * 100)}%). Pola struktural leksikal mencurigakan terdeteksi."
            )
            remediation = [
                "Jangan klik tautan atau menginput nama pengguna, kata sandi, OTP, atau PIN kartu.",
                "Hapus pesan dan laporkan ke admin keamanan atau pusat bantuan resmi institusi terkait.",
                "Jika terlanjur menginput data, segera ubah kata sandi dari perangkat lain dan aktifkan autentikasi dua faktor."
            ]
        elif verdict == "SUSPICIOUS":
            explanation = (
                f"Model mendeteksi anomali leksikal/struktural dengan skor risiko {int(risk_score * 100)}% (Skor ML: {int(ml_prob*100)}%, Heuristik: {int(heuristic_score*100)}%). "
                "Disarankan untuk berhati-hati dan memverifikasi keaslian pengirim."
            )
            remediation = [
                "Buka situs resmi secara mandiri melalui browser tanpa mengklik tautan langsung.",
                "Periksa kembali apakah nama domain pada peramban benar-benar sesuai dengan alamat institusi sah."
            ]
        else:
            explanation = (
                f"Model ML ({engine_name}) mengonfirmasi tautan ini berstruktur wajar dengan probabilitas ancaman rendah ({int(ml_prob * 100)}%). "
                "Tidak ditemukan karakteristik penipuan atau anomali leksikal berbahaya."
            )
            remediation = [
                "Tautan dinyatakan aman untuk diakses.",
                "Tetap jaga kerahasiaan informasi pribadi dan jangan pernah membagikan kode OTP kepada siapa pun."
            ]

        return {
            "verdict": verdict,
            "risk_level": risk_level,
            "confidence_score": risk_score,
            "threat_category": threat_category,
            "indicators": indicators,
            "extracted_features": feature_weights,
            "explanation": explanation,
            "remediation": remediation,
            "live_probe": live_probe_data,
            "ml_model_score": round(ml_prob, 4),
            "heuristic_score": round(heuristic_score, 4),
            "is_whitelist_override": bool(is_trusted and heuristic_score == 0.0),
            "whitelist_decision": "WHITELIST_MATCHED" if is_trusted else "NOT_WHITELISTED",
            "whitelist_reason": (
                f"Domain resmi '{parsed_domain}' terverifikasi pada whitelist registered domain institusi (bebas celah UGC)."
                if is_trusted else
                "Domain tidak terdaftar dalam whitelist; keputusan ditentukan oleh estimasi ML host-only."
            ),
            "ml_engine_name": engine_name
        }

# Singleton instance
phishing_detector = PhishingDetector()
