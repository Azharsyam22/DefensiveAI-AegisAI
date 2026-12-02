"""
Module: backend/ml/features.py
Deskripsi: Ekstraksi fitur leksikal murni dari string URL (URL-only Lexical Features).
Pencegahan Target-Time Data Leakage: Tidak ada satu pun fitur yang diambil dari konten DOM/HTML/halaman web.

Menyediakan 3 setelan fitur sesuai protokol evaluasi FASE 1:
(a) Original: 34 fitur leksikal dari string URL mentah.
(b) Normalized: 32 fitur dari URL ternormalisasi (tanpa is_https dan char_continuation_rate).
(c) Host-Only: 19 fitur murni berbasis host/domain (seluruh fitur path & query dibuang).
"""

import re
import math
import ipaddress
from urllib.parse import urlparse
from typing import Dict, Any, List, Tuple
import tldextract

try:
    from backend.ml.normalization import normalize_url, extract_host_and_path, extract_host_only
except ImportError:
    from ml.normalization import normalize_url, extract_host_and_path, extract_host_only

# TLD yang sering disalahgunakan dalam kampanye phishing / gratisan
SUSPICIOUS_TLDS = {
    "xyz", "top", "club", "work", "tk", "ml", "ga", "cf", "gq",
    "surf", "click", "buzz", "monster", "live", "icu", "cam", "pw",
    "bid", "stream", "racing", "win", "party", "accountant", "date",
    "faith", "review", "country", "kim", "cricket", "science"
}

# Kata kunci berisiko tinggi / umpan rekayasa sosial
HIGH_RISK_KEYWORDS = [
    "login", "verify", "account", "update", "banking", "secure", "password",
    "credential", "suspend", "confirm", "urgent", "blocked", "segera",
    "rekening", "verifikasi", "pemblokiran", "hadiah", "undian", "wallet",
    "signin", "auth", "recover", "security", "support", "billing", "invoice",
    "payment", "dispute", "session", "access", "admin", "token", "otp"
]

# Brand populer yang sering menjadi target peniruan / combosquatting
TARGET_BRANDS = [
    "paypal", "apple", "microsoft", "google", "netflix", "amazon", "facebook",
    "instagram", "whatsapp", "bca", "mandiri", "bri", "bni", "cimb", "tokopedia",
    "shopee", "gojek", "grab", "dana", "ovo", "binance", "metamask", "steam"
]

# Domain URL Shortener umum
SHORTENER_DOMAINS = {
    "bit.ly", "tinyurl.com", "t.co", "cutt.ly", "is.gd", "buff.ly", "ow.ly",
    "s.id", "linktr.ee", "rb.gy", "v.gd", "shorturl.at", "tiny.cc", "goo.gl"
}

# ==============================================================================
# DEFINISI NAMA FITUR TIAP SETELAN
# ==============================================================================

FEATURE_NAMES_ORIGINAL = [
    "url_length",
    "domain_length",
    "path_length",
    "query_length",
    "is_https",
    "is_ip",
    "has_port",
    "dot_count",
    "hyphen_count",
    "underscore_count",
    "slash_count",
    "question_count",
    "equal_count",
    "at_count",
    "ampersand_count",
    "exclamation_count",
    "tilde_count",
    "percent_count",
    "digit_count",
    "digit_ratio",
    "letter_count",
    "letter_ratio",
    "special_char_count",
    "special_char_ratio",
    "subdomain_count",
    "domain_entropy",
    "url_entropy",
    "path_entropy",
    "has_punycode",
    "is_shortener",
    "suspicious_tld",
    "suspicious_keyword_count",
    "brand_in_subdomain_or_path",
    "char_continuation_rate"
]

FEATURE_NAMES_NORMALIZED = [
    "url_length",
    "domain_length",
    "path_length",
    "query_length",
    "is_ip",
    "has_port",
    "dot_count",
    "hyphen_count",
    "underscore_count",
    "slash_count",
    "question_count",
    "equal_count",
    "at_count",
    "ampersand_count",
    "exclamation_count",
    "tilde_count",
    "percent_count",
    "digit_count",
    "digit_ratio",
    "letter_count",
    "letter_ratio",
    "special_char_count",
    "special_char_ratio",
    "subdomain_count",
    "domain_entropy",
    "url_entropy",
    "path_entropy",
    "has_punycode",
    "is_shortener",
    "suspicious_tld",
    "suspicious_keyword_count",
    "brand_in_subdomain_or_path"
]

FEATURE_NAMES_HOST_ONLY = [
    "host_length",
    "is_ip",
    "has_port",
    "dot_count",
    "hyphen_count",
    "underscore_count",
    "digit_count",
    "digit_ratio",
    "letter_count",
    "letter_ratio",
    "special_char_count",
    "special_char_ratio",
    "subdomain_count",
    "domain_entropy",
    "has_punycode",
    "is_shortener",
    "suspicious_tld",
    "suspicious_keyword_count",
    "brand_in_subdomain"
]

# Alias default
FEATURE_NAMES = FEATURE_NAMES_ORIGINAL

# ==============================================================================
# FUNGSI UTILITAS ENTROPI & IP
# ==============================================================================

def calculate_shannon_entropy(text: str) -> float:
    """Menghitung nilai Shannon Entropy dari sebuah string teks."""
    if not text:
        return 0.0
    length = len(text)
    counts: Dict[str, int] = {}
    for char in text:
        counts[char] = counts.get(char, 0) + 1
    entropy = 0.0
    for count in counts.values():
        p = count / length
        entropy -= p * math.log2(p)
    return round(entropy, 4)

def check_is_ip(hostname: str) -> int:
    """Mengecek apakah hostname merupakan alamat IP IPv4 atau IPv6 langsung."""
    if not hostname:
        return 0
    clean = hostname.split(':')[0].strip('[]')
    try:
        ipaddress.ip_address(clean)
        return 1
    except ValueError:
        return 0

# ==============================================================================
# SETELAN FITUR (A): ASLI 34 FITUR
# ==============================================================================

def extract_features_original(url: str) -> List[float]:
    """
    (a) Mengekstrak 34 fitur leksikal dari string URL mentah.
    """
    raw_url = str(url).strip()
    if not raw_url:
        return [0.0] * len(FEATURE_NAMES_ORIGINAL)

    full_url = raw_url if "://" in raw_url else f"http://{raw_url}"
    parsed = urlparse(full_url)

    scheme = parsed.scheme.lower()
    netloc = parsed.netloc.lower()
    path = parsed.path
    query = parsed.query

    host = netloc.split(':')[0] if netloc else parsed.path.split('/')[0].split(':')[0].lower()

    extracted = tldextract.extract(full_url)
    subdomain = extracted.subdomain.lower()
    domain = extracted.domain.lower()
    suffix = extracted.suffix.lower()
    registered_domain = (getattr(extracted, 'top_domain_under_public_suffix', None) or domain).lower()

    url_length = float(len(raw_url))
    domain_length = float(len(host))
    path_length = float(len(path))
    query_length = float(len(query))

    is_https = 1.0 if scheme == "https" or raw_url.startswith("https://") else 0.0
    is_ip = float(check_is_ip(host))
    has_port = 1.0 if ":" in netloc and not host.startswith("[") else 0.0

    dot_count = float(raw_url.count('.'))
    hyphen_count = float(raw_url.count('-'))
    underscore_count = float(raw_url.count('_'))
    slash_count = float(raw_url.count('/'))
    question_count = float(raw_url.count('?'))
    equal_count = float(raw_url.count('='))
    at_count = float(raw_url.count('@'))
    ampersand_count = float(raw_url.count('&'))
    exclamation_count = float(raw_url.count('!'))
    tilde_count = float(raw_url.count('~'))
    percent_count = float(raw_url.count('%'))

    digit_count = float(sum(c.isdigit() for c in raw_url))
    digit_ratio = round(digit_count / max(url_length, 1.0), 4)
    letter_count = float(sum(c.isalpha() for c in raw_url))
    letter_ratio = round(letter_count / max(url_length, 1.0), 4)

    special_chars = sum(1 for c in raw_url if not c.isalnum() and c not in [':', '/', '.', '-'])
    special_char_count = float(special_chars)
    special_char_ratio = round(special_char_count / max(url_length, 1.0), 4)

    subdomain_parts = [p for p in subdomain.split('.') if p]
    subdomain_count = float(len(subdomain_parts))

    domain_entropy = calculate_shannon_entropy(host)
    url_entropy = calculate_shannon_entropy(raw_url)
    path_entropy = calculate_shannon_entropy(path)

    has_punycode = 1.0 if "xn--" in host else 0.0
    is_shortener = 1.0 if registered_domain in SHORTENER_DOMAINS or host in SHORTENER_DOMAINS else 0.0

    main_tld = suffix.split('.')[-1] if suffix else ""
    suspicious_tld = 1.0 if main_tld in SUSPICIOUS_TLDS else 0.0

    lower_url = raw_url.lower()
    kw_count = float(sum(1 for kw in HIGH_RISK_KEYWORDS if kw in lower_url))

    brand_spoofed = 0.0
    for b in TARGET_BRANDS:
        if b in lower_url:
            if domain == b:
                continue
            if b in subdomain or b in path or b in domain:
                brand_spoofed = 1.0
                break
    brand_in_subdomain_or_path = brand_spoofed

    max_repeat = 1
    cur_repeat = 1
    for i in range(1, len(raw_url)):
        if raw_url[i] == raw_url[i - 1]:
            cur_repeat += 1
            if cur_repeat > max_repeat:
                max_repeat = cur_repeat
        else:
            cur_repeat = 1
    char_continuation_rate = float(max_repeat)

    return [
        url_length, domain_length, path_length, query_length,
        is_https, is_ip, has_port, dot_count, hyphen_count,
        underscore_count, slash_count, question_count, equal_count,
        at_count, ampersand_count, exclamation_count, tilde_count,
        percent_count, digit_count, digit_ratio, letter_count,
        letter_ratio, special_char_count, special_char_ratio,
        subdomain_count, domain_entropy, url_entropy, path_entropy,
        has_punycode, is_shortener, suspicious_tld, kw_count,
        brand_in_subdomain_or_path, char_continuation_rate
    ]

# ==============================================================================
# SETELAN FITUR (B): TERNORMALISASI (32 FITUR, TANPA IS_HTTPS & CHAR_CONT)
# ==============================================================================

def extract_features_normalized(url: str) -> List[float]:
    """
    (b) Mengekstrak 32 fitur dari URL ternormalisasi (tanpa is_https dan char_continuation_rate).
    """
    norm = normalize_url(url)
    if not norm:
        return [0.0] * len(FEATURE_NAMES_NORMALIZED)

    host, path_query = extract_host_and_path(norm)
    path = path_query.split('?')[0] if '?' in path_query else path_query
    query = path_query.split('?')[1] if '?' in path_query else ""

    host_clean = host.split(':')[0]
    extracted = tldextract.extract(f"http://{norm}")
    subdomain = extracted.subdomain.lower()
    domain = extracted.domain.lower()
    suffix = extracted.suffix.lower()
    registered_domain = (getattr(extracted, 'top_domain_under_public_suffix', None) or domain).lower()

    url_length = float(len(norm))
    domain_length = float(len(host_clean))
    path_length = float(len(path))
    query_length = float(len(query))

    is_ip = float(check_is_ip(host_clean))
    has_port = 1.0 if ":" in host and not host_clean.startswith("[") else 0.0

    dot_count = float(norm.count('.'))
    hyphen_count = float(norm.count('-'))
    underscore_count = float(norm.count('_'))
    slash_count = float(norm.count('/'))
    question_count = float(norm.count('?'))
    equal_count = float(norm.count('='))
    at_count = float(norm.count('@'))
    ampersand_count = float(norm.count('&'))
    exclamation_count = float(norm.count('!'))
    tilde_count = float(norm.count('~'))
    percent_count = float(norm.count('%'))

    digit_count = float(sum(c.isdigit() for c in norm))
    digit_ratio = round(digit_count / max(url_length, 1.0), 4)
    letter_count = float(sum(c.isalpha() for c in norm))
    letter_ratio = round(letter_count / max(url_length, 1.0), 4)

    special_chars = sum(1 for c in norm if not c.isalnum() and c not in [':', '/', '.', '-'])
    special_char_count = float(special_chars)
    special_char_ratio = round(special_char_count / max(url_length, 1.0), 4)

    subdomain_parts = [p for p in subdomain.split('.') if p]
    subdomain_count = float(len(subdomain_parts))

    domain_entropy = calculate_shannon_entropy(host_clean)
    url_entropy = calculate_shannon_entropy(norm)
    path_entropy = calculate_shannon_entropy(path)

    has_punycode = 1.0 if "xn--" in host_clean else 0.0
    is_shortener = 1.0 if registered_domain in SHORTENER_DOMAINS or host_clean in SHORTENER_DOMAINS else 0.0

    main_tld = suffix.split('.')[-1] if suffix else ""
    suspicious_tld = 1.0 if main_tld in SUSPICIOUS_TLDS else 0.0

    kw_count = float(sum(1 for kw in HIGH_RISK_KEYWORDS if kw in norm))

    brand_spoofed = 0.0
    for b in TARGET_BRANDS:
        if b in norm:
            if domain == b:
                continue
            if b in subdomain or b in path or b in domain:
                brand_spoofed = 1.0
                break
    brand_in_subdomain_or_path = brand_spoofed

    return [
        url_length, domain_length, path_length, query_length,
        is_ip, has_port, dot_count, hyphen_count,
        underscore_count, slash_count, question_count, equal_count,
        at_count, ampersand_count, exclamation_count, tilde_count,
        percent_count, digit_count, digit_ratio, letter_count,
        letter_ratio, special_char_count, special_char_ratio,
        subdomain_count, domain_entropy, url_entropy, path_entropy,
        has_punycode, is_shortener, suspicious_tld, kw_count,
        brand_in_subdomain_or_path
    ]

# ==============================================================================
# SETELAN FITUR (C): HOST-ONLY (19 FITUR, TANPA PATH / QUERY)
# ==============================================================================

def extract_features_host_only(url: str) -> List[float]:
    """
    (c) Mengekstrak 19 fitur murni berbasis host/domain dari URL.
    Seluruh komponen path, query, skema, dan www diabaikan.
    """
    host = extract_host_only(url)
    if not host:
        return [0.0] * len(FEATURE_NAMES_HOST_ONLY)

    host_clean = host.split(':')[0]
    extracted = tldextract.extract(f"http://{host_clean}")
    subdomain = extracted.subdomain.lower()
    domain = extracted.domain.lower()
    suffix = extracted.suffix.lower()
    registered_domain = (getattr(extracted, 'top_domain_under_public_suffix', None) or domain).lower()

    host_length = float(len(host_clean))
    is_ip = float(check_is_ip(host_clean))
    has_port = 1.0 if ":" in host and not host_clean.startswith("[") else 0.0

    dot_count = float(host_clean.count('.'))
    hyphen_count = float(host_clean.count('-'))
    underscore_count = float(host_clean.count('_'))

    digit_count = float(sum(c.isdigit() for c in host_clean))
    digit_ratio = round(digit_count / max(host_length, 1.0), 4)
    letter_count = float(sum(c.isalpha() for c in host_clean))
    letter_ratio = round(letter_count / max(host_length, 1.0), 4)

    special_chars = sum(1 for c in host_clean if not c.isalnum() and c not in ['.', '-'])
    special_char_count = float(special_chars)
    special_char_ratio = round(special_char_count / max(host_length, 1.0), 4)

    subdomain_parts = [p for p in subdomain.split('.') if p]
    subdomain_count = float(len(subdomain_parts))

    domain_entropy = calculate_shannon_entropy(host_clean)
    has_punycode = 1.0 if "xn--" in host_clean else 0.0
    is_shortener = 1.0 if registered_domain in SHORTENER_DOMAINS or host_clean in SHORTENER_DOMAINS else 0.0

    main_tld = suffix.split('.')[-1] if suffix else ""
    suspicious_tld = 1.0 if main_tld in SUSPICIOUS_TLDS else 0.0

    kw_count = float(sum(1 for kw in HIGH_RISK_KEYWORDS if kw in host_clean))

    brand_in_sub = 0.0
    for b in TARGET_BRANDS:
        if b in host_clean:
            if domain == b:
                continue
            if b in subdomain or b in domain:
                brand_in_sub = 1.0
                break

    return [
        host_length,
        is_ip,
        has_port,
        dot_count,
        hyphen_count,
        underscore_count,
        digit_count,
        digit_ratio,
        letter_count,
        letter_ratio,
        special_char_count,
        special_char_ratio,
        subdomain_count,
        domain_entropy,
        has_punycode,
        is_shortener,
        suspicious_tld,
        kw_count,
        brand_in_sub
    ]

# Backward compatibility
def extract_url_features(url: str) -> List[float]:
    """Fungsi pembungkus kompatibel mundur."""
    return extract_features_original(url)
