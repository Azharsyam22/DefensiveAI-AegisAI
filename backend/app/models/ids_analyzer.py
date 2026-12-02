import re
from typing import Dict, Any, List
from datetime import datetime
import numpy as np
from sklearn.ensemble import IsolationForest

class IDSAnalyzer:
    def __init__(self):
        # Attack signatures with regex and category
        self.signatures = [
            (r"(union\s+select|select\s+.*\s+from|or\s+1\s*=\s*1|information_schema|--\s*$|;\s*drop\s+table)", "SQL Injection", "WAF Block Rule: Detect SQL Meta-characters and Tautologies"),
            (r"(<script.*?>|javascript:|onerror\s*=|onload\s*=|alert\(|<img\s+src=x)", "Cross-Site Scripting (XSS)", "Input Sanitization & Content Security Policy (CSP) Enforcement"),
            (r"(\.\./|\.\.\\|/etc/passwd|/windows/win\.ini|/proc/self/environ|boot\.ini)", "Directory Traversal / LFI", "Path Canonicalization & Chroot / Jailed filesystem access"),
            (r"(169\.254\.169\.254|metadata\.google|localhost:8080|127\.0\.0\.1:)", "Server-Side Request Forgery (SSRF)", "Egress Network Filtering & Restrict Cloud Metadata Access"),
            (r"(\$\{jndi:(ldap|rmi|dns):|jndi:)", "Log4j JNDI Remote Code Execution", "Patch Log4j to >= 2.17.1 & Disable JNDI Lookup"),
            (r"(\(\)\s*\{|;\s*cat\s+/etc/passwd|\|\s*whoami|\$\(whoami\))", "Command Injection / Shellshock", "Strict Argument Validation & Restrict Shell Execution"),
            (r"(nikto|sqlmap|nmap|dirbuster|gobuster|masscan|zgrab|acunetix|wpscan)", "Automated Security Scanner Probe", "Rate Limiting & Threat Intelligence IP Blacklist"),
            (r"(\.env|\.git/config|wp-config\.php|phpmyadmin|actuator/env|\.aws/credentials)", "Sensitive File & Config Exposure Probe", "Restrict access via Web Server (.htaccess / nginx config)"),
            (r"(cmd\.exe|/bin/sh|/bin/bash|powershell\s+-enc|wget\s+http|curl\s+-O)", "Remote Command Execution (RCE)", "Disable shell execution privileges & monitor process tree"),
        ]
        self._init_anomaly_model()

    def _init_anomaly_model(self):
        # Comprehensive feature vectors representing standard normal web traffic:
        # [status_code_numeric, url_length, has_query_param, is_post_method, is_error_status]
        normal_samples = np.array([
            [200, 15, 0, 0, 0],
            [200, 25, 1, 0, 0],
            [200, 32, 1, 1, 0],
            [304, 18, 0, 0, 0],
            [200, 45, 1, 0, 0],
            [200, 22, 0, 0, 0],
            [301, 12, 0, 0, 0],
            [200, 50, 1, 1, 0],
            [200, 28, 0, 0, 0],
            [200, 60, 1, 0, 0],
            [200, 19, 0, 0, 0],
            [200, 35, 1, 0, 0],
            [200, 42, 1, 0, 0],
            [204, 10, 0, 1, 0],
            [200, 55, 1, 1, 0],
            [304, 25, 0, 0, 0],
            [200, 38, 1, 0, 0],
            [404, 30, 0, 0, 1],
            [200, 48, 1, 0, 0],
            [200, 24, 0, 0, 0],
        ])
        self.iso_forest = IsolationForest(contamination=0.05, random_state=42)
        self.iso_forest.fit(normal_samples)

    def parse_log_line(self, line: str, line_no: int) -> Dict[str, Any]:
        """Parses common log formats (CLF, Nginx, or unstructured log)."""
        line = line.strip()
        if not line:
            return None

        # Standard Common Log Format (CLF) regex
        # 127.0.0.1 - - [10/Oct/2026:13:55:36 +0700] "GET /index.php?id=1 HTTP/1.1" 200 2326
        clf_pattern = r'^(\S+)\s+\S+\s+\S+\s+\[([^\]]+)\]\s+"([A-Z]+)\s+([^"\s]+)\s+HTTP/[0-9.]+"\s+(\d{3})'
        match = re.match(clf_pattern, line)

        if match:
            ip, timestamp, method, endpoint, status = match.groups()
            status_code = int(status)
        else:
            # Fallback simple extractor
            ip_match = re.search(r'\b(?:\d{1,3}\.){3}\d{1,3}\b', line)
            ip = ip_match.group(0) if ip_match else "192.168.1.100"

            method_match = re.search(r'\b(GET|POST|PUT|DELETE|HEAD|OPTIONS|CONNECT)\b', line)
            method = method_match.group(0) if method_match else "GET"

            status_match = re.search(r'\b(200|201|301|302|304|400|401|403|404|500|502|503)\b', line)
            status_code = int(status_match.group(0)) if status_match else 200

            endpoint_match = re.search(r'(?:GET|POST|PUT|DELETE)\s+([^\s]+)', line)
            endpoint = endpoint_match.group(1) if endpoint_match else line[:50]
            timestamp = datetime.now().strftime("%d/%b/%Y:%H:%M:%S +0700")

        # Feature vector for Isolation Forest
        has_query = 1 if "?" in endpoint else 0
        is_post = 1 if method in ["POST", "PUT"] else 0
        is_error = 1 if status_code >= 400 else 0
        feature_vec = np.array([[status_code, len(endpoint), has_query, is_post, is_error]])

        # Isolation forest anomaly prediction (-1 is anomaly, 1 is normal)
        ml_anomaly = self.iso_forest.predict(feature_vec)[0] == -1
        ml_score = float(self.iso_forest.score_samples(feature_vec)[0])  # lower is more anomalous
        normalized_anomaly_score = round(max(0.05, min(0.99, (0.5 - ml_score) * 1.5)), 3)

        # Check against signature database
        attack_category = "Normal"
        mitigation = "Lalu lintas sesuai baseline normal"
        is_attack = False

        lower_line = line.lower()
        for pat, cat, mit in self.signatures:
            if re.search(pat, lower_line):
                attack_category = cat
                mitigation = mit
                is_attack = True
                normalized_anomaly_score = max(normalized_anomaly_score, 0.88)
                break

        # Check status 401/403 brute force clustering pattern
        if not is_attack and status_code in [401, 403] and ("login" in endpoint.lower() or "admin" in endpoint.lower()):
            attack_category = "Brute Force / Credential Stuffing"
            mitigation = "Implementasi Account Lockout & Captcha / Rate Limit 5 req/min"
            normalized_anomaly_score = max(normalized_anomaly_score, 0.78)
            is_attack = True

        return {
            "line_number": line_no,
            "raw_log": line,
            "timestamp": timestamp,
            "source_ip": ip,
            "method": method,
            "endpoint": endpoint,
            "status_code": status_code,
            "anomaly_score": normalized_anomaly_score,
            "attack_category": attack_category,
            "is_anomaly": is_attack or ml_anomaly,
            "mitigation": mitigation
        }

    def analyze_logs(self, raw_logs: str) -> Dict[str, Any]:
        """Analyzes multi-line log dump."""
        lines = [l for l in raw_logs.split("\n") if l.strip()]
        total = len(lines)
        if total == 0:
            return {
                "total_analyzed": 0,
                "anomalies_detected": 0,
                "anomaly_ratio": 0.0,
                "severity_breakdown": {"Low": 0, "Medium": 0, "High": 0, "Critical": 0},
                "attack_breakdown": {},
                "flagged_events": [],
                "defense_summary": "Tidak ada log yang dimasukkan.",
                "recommended_rules": []
            }

        flagged = []
        attack_counts = {}
        severity_counts = {"Low": 0, "Medium": 0, "High": 0, "Critical": 0}

        for idx, line in enumerate(lines, 1):
            parsed = self.parse_log_line(line, idx)
            if not parsed:
                continue

            if parsed["is_anomaly"] or parsed["attack_category"] != "Normal":
                score = parsed["anomaly_score"]
                if score >= 0.85:
                    severity = "Critical"
                elif score >= 0.70:
                    severity = "High"
                elif score >= 0.40:
                    severity = "Medium"
                else:
                    severity = "Low"

                severity_counts[severity] += 1
                cat = parsed["attack_category"]
                attack_counts[cat] = attack_counts.get(cat, 0) + 1

                flagged.append({
                    "line_number": parsed["line_number"],
                    "raw_log": parsed["raw_log"],
                    "timestamp": parsed["timestamp"],
                    "source_ip": parsed["source_ip"],
                    "method": parsed["method"],
                    "endpoint": parsed["endpoint"],
                    "status_code": parsed["status_code"],
                    "anomaly_score": parsed["anomaly_score"],
                    "attack_category": parsed["attack_category"],
                    "mitigation": parsed["mitigation"]
                })

        anomalies_count = len(flagged)
        anomaly_ratio = round((anomalies_count / total), 3)

        # Generate summary
        if anomalies_count > 0:
            top_attack = max(attack_counts, key=attack_counts.get)
            defense_summary = (
                f"Analisis IDS/IPS berbasis AI mendeteksi {anomalies_count} anomali keamanan dari {total} log event "
                f"({int(anomaly_ratio * 100)}% traffic flagged). Vektor serangan paling dominan adalah '{top_attack}'. "
                f"Tindakan mitigasi aktif disarankan untuk IP yang teridentifikasi."
            )
        else:
            defense_summary = (
                f"Semua {total} log event berada dalam distribusi traffic normal. "
                "Tidak ditemukan indikasi exploit scanner, injeksi SQL, path traversal, atau serangan brute force."
            )

        # Generate recommended firewall / Suricata rules
        recommended_rules = []
        if "SQL Injection" in attack_counts:
            recommended_rules.append('alert http any any -> $HTTP_SERVERS any (msg:"ET DEFENSIVE-AI SQLi Detected"; content:"union select"; nocase; sid:1000001; rev:1;)')
        if "Cross-Site Scripting (XSS)" in attack_counts:
            recommended_rules.append('SecRule ARGS "@rx <script.*?>" "id:1000002,phase:2,deny,status:403,msg:\'XSS Attack Blocked by Defensive AI\'"')
        if "Directory Traversal / LFI" in attack_counts:
            recommended_rules.append(r'SecRule REQUEST_URI "@rx \.\./" "id:1000003,phase:1,deny,status:403,msg:\'Directory Traversal Blocked\'"')
        if "Automated Security Scanner Probe" in attack_counts:
            recommended_rules.append('iptables -A INPUT -p tcp --dport 80 -m connlimit --connlimit-above 25 -j REJECT --reject-with tcp-reset')
        if not recommended_rules:
            recommended_rules.append("# Traffic normal - terapkan default deny untuk port yang tidak digunakan")

        return {
            "total_analyzed": total,
            "anomalies_detected": anomalies_count,
            "anomaly_ratio": anomaly_ratio,
            "severity_breakdown": severity_counts,
            "attack_breakdown": attack_counts,
            "flagged_events": flagged,
            "defense_summary": defense_summary,
            "recommended_rules": recommended_rules
        }

# Singleton instance
ids_analyzer = IDSAnalyzer()
