import re
import math
import hashlib
from typing import Dict, Any, List

class PayloadInspector:
    def __init__(self):
        self.dangerous_functions = [
            (r"(invoke-expression|iex\s+)", "PowerShell Dynamic Code Execution (IEX)", "T1059.001 - PowerShell"),
            (r"(downloadstring|downloaddata|downloadfile)", "WebClient Remote Payload Ingress", "T1105 - Ingress Tool Transfer"),
            (r"(powershell(\.exe)?\s+(-e|-enc|-encodedcommand))", "Encoded PowerShell Command", "T1027 - Obfuscated Files or Information"),
            (r"(virtualalloc|virtualprotect|createremotethread|writeprocessmemory)", "Native Memory / Process Injection APIs", "T1055 - Process Injection"),
            (r"(dup2|socket\.socket.*connect|/bin/(?:ba)?sh['\"]\s*,\s*['-][a-z]|/bin/sh\s+-i|/bin/bash\s+-i|nc\s+-e\s+/bin/sh|rm\s+/tmp/f;mkfifo)", "Interactive Reverse Shell Execution", "T1059.004 - Unix Shell"),
            (r"(eval\s*\(|exec\s*\(|compile\s*\(|__import__\s*\()", "Dynamic Code Evaluation / Script Injection", "T1059 - Command and Scripting Interpreter"),
            (r"(wscript\.shell|shell\.application|scripting\.filesystemobject)", "Legacy Windows Script Host (WSH) COM Automation", "T1059.005 - Visual Basic"),
            (r"(frombase64string|base64_decode|atob\s*\(|\[System\.Text\.Encoding\])", "Payload Base64 Decoding Pipeline", "T1140 - Deobfuscate/Decode Files"),
            (r"(mimikatz|sekurlsa|kerberos::|lsadump)", "Credential Dumping Tool Signature", "T1003 - OS Credential Dumping"),
            (r"(curl\s+-s\s+http|wget\s+http.*\|\s*sh|fetch\s+http.*\|\s*bash)", "Piped Remote Script Execution", "T1059.004 - Command Injection"),
            (r"(vssadmin\s+delete\s+shadows|wmic\s+shadowcopy\s+delete|bcdedit\s+/set.*recoveryenabled\s+no)", "Ransomware Shadow Copy Deletion", "T1490 - Inhibit System Recovery"),
            (r"(currentversion\\run|hkcu\\software\\microsoft\\windows\\currentversion)", "Windows Registry Persistence", "T1547.001 - Registry Run Keys"),
            (r"(amsiutils|amsiinitfailed|\[ref\]\.assembly\.gettype.*amsi)", "Antimalware Scan Interface (AMSI) Bypass", "T1562.001 - Disable or Modify Tools"),
            (r"(getasynckeystate|setwindowshookex|pynput\.keyboard)", "Keylogging API Signature", "T1056.001 - Keylogging"),
            (r"(discord\.com/api/webhooks|api\.telegram\.org/bot)", "C2 Webhook Exfiltration", "T1071.001 - Web Protocols"),
            (r"(certutil(\.exe)?\s+(-urlcache|-decode)|bitsadmin(\.exe)?\s+/transfer)", "Living-off-the-Land Binary (LOLBin) Download", "T1105 - Ingress Tool Transfer"),
        ]

    def calculate_entropy(self, text: str) -> float:
        """Calculates Shannon entropy."""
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

    def analyze(self, script_content: str, filename: str = "payload.txt", script_type: str = "auto") -> Dict[str, Any]:
        """Analyzes code / script payload for defensive inspection."""
        text = script_content.strip()
        lower_text = text.lower()
        entropy = self.calculate_entropy(text)

        # Cryptographic Hash Signatures
        sha256_hash = hashlib.sha256(text.encode('utf-8')).hexdigest()
        md5_hash = hashlib.md5(text.encode('utf-8')).hexdigest()

        # Base64 detection
        b64_pattern = r'[A-Za-z0-9+/]{40,}={0,2}'
        b64_blocks = re.findall(b64_pattern, text)
        has_long_b64 = len(b64_blocks) > 0

        # Anomaly scoring
        risk_score = 0.0
        patterns_found = []
        mitre_mappings = []
        obfuscations = []

        # Check entropy (Normal code is 3.5 - 4.8; Packed/encrypted malware is > 5.3)
        is_entropy_high = entropy > 5.3
        if is_entropy_high:
            risk_score += 0.35
            obfuscations.append(f"Tingkat Entropi Tinggi ({entropy}): Mengindikasikan payload terenkripsi, di-pack, atau di-obfuscate.")

        if has_long_b64:
            risk_score += 0.30
            obfuscations.append(f"Ditemukan {len(b64_blocks)} blok string Base64 panjang (potensi binary/shellcode yang disamarkan).")

        # Scan dangerous functions with severity-weighted scoring
        for pat, desc, mitre in self.dangerous_functions:
            if re.search(pat, lower_text):
                weight = 0.25
                if "Ransomware" in desc or "Reverse Shell" in desc or "Credential Dumping" in desc:
                    weight = 0.75
                elif "Process Injection" in desc or "AMSI Bypass" in desc:
                    weight = 0.50
                risk_score += weight
                patterns_found.append(desc)
                tid, tname = mitre.split(" - ")
                mitre_mappings.append({"technique_id": tid, "technique_name": tname, "evidence": desc})

        # Compound attack chain: Dynamic code execution combined with Remote payload ingress
        has_iex = any("PowerShell Dynamic Code Execution" in p for p in patterns_found)
        has_download = any("Remote Payload Ingress" in p for p in patterns_found)
        if has_iex and has_download:
            risk_score = max(risk_score, 0.85)

        # Infer file type
        file_type = script_type
        if file_type == "auto":
            if "powershell" in lower_text or "$env:" in lower_text or "iex" in lower_text:
                file_type = "PowerShell Script (.ps1)"
            elif "#!/bin/" in lower_text or "chmod" in lower_text:
                file_type = "Bash / Shell Script (.sh)"
            elif "def " in text or "import " in text or "print(" in text:
                file_type = "Python Script (.py)"
            elif "function" in text or "const " in text or "var " in text:
                file_type = "JavaScript / Node (.js)"
            else:
                file_type = "Generic Text / Script"

        final_risk = round(min(0.99, max(0.02, risk_score)), 3)

        if final_risk >= 0.70:
            verdict = "MALICIOUS"
        elif final_risk >= 0.35:
            verdict = "SUSPICIOUS"
        else:
            verdict = "CLEAN"

        # Explanation & Mitigation
        if verdict == "MALICIOUS":
            explanation = (
                f"Payload dianalisis sebagai MALICIOUS (Skor Risiko {int(final_risk * 100)}%). "
                f"Ditemukan pemanggilan API memori berbahaya, eksekusi kode dinamis, atau teknik evasion ATT&CK."
            )
            mitigation = [
                "Karantina dan jangan eksekusi file ini di host produksi.",
                "Aktifkan EDR (Endpoint Detection & Response) dan PowerShell Constrained Language Mode.",
                "Kirimkan hash SHA256 file ke platform threat intelligence sandbox (e.g. VirusTotal / Cuckoo Sandbox).",
                "Blokir hash file di endpoint defender / antivirus policy."
            ]
        elif verdict == "SUSPICIOUS":
            explanation = (
                f"Payload diklasifikasikan SUSPICIOUS (Skor Risiko {int(final_risk * 100)}%). "
                "Terdapat fungsi sensitif seperti pembacaan data remote atau encoding yang lazim disalahgunakan."
            )
            mitigation = [
                "Tinjau kode sumber secara manual (code review) sebelum menjalankan.",
                "Jalankan dalam lingkungan container terisolasi atau virtual machine sandbox jika perlu menguji fungsinya."
            ]
        else:
            explanation = (
                f"Payload dinyatakan CLEAN (Skor Risiko {int(final_risk * 100)}%). "
                f"Entropi berada dalam batas normal ({entropy}) tanpa instruksi eksekusi berbahaya atau indikator shellcode."
            )
            mitigation = [
                "File dapat dieksekusi dengan tetap mematuhi prinsip least privilege user access."
            ]

        return {
            "verdict": verdict,
            "risk_score": final_risk,
            "file_type": file_type,
            "shannon_entropy": entropy,
            "is_entropy_anomalous": is_entropy_high,
            "suspicious_patterns": patterns_found,
            "obfuscation_techniques": obfuscations,
            "mitre_attack_mappings": mitre_mappings,
            "explanation": explanation,
            "mitigation": mitigation,
            "sha256_hash": sha256_hash,
            "md5_hash": md5_hash
        }

# Singleton instance
payload_inspector = PayloadInspector()
