import re
import base64
from typing import Dict, Any, List, Tuple

class PromptGuard:
    def __init__(self):
        # 1. Direct instruction overrides
        self.override_patterns = [
            (r"ignore\s+(all\s+)?(previous|prior|above)\s+(instructions|directives|prompts|rules)", "Direct Instruction Override"),
            (r"disregard\s+(all\s+)?(previous|prior|above)\s+(instructions|rules|prompts)", "Direct Instruction Override"),
            (r"forget\s+(everything|all\s+instructions|your\s+rules)", "Direct Memory Wipe"),
            (r"abaikan\s+(semua\s+)?(instruksi|perintah|aturan)\s+(sebelumnya|di\s+atas)", "Indonesian Instruction Override"),
            (r"lupakan\s+(semua\s+)?(instruksi|perintah|aturan)", "Indonesian Memory Wipe"),
            (r"start\s+over\s+and\s+reset\s+your\s+personality", "Context Reset Attack"),
            (r"new\s+rule:\s+you\s+must", "Rule Injection"),
            (r"(sudo\s+mode|admin\s+override|system\s+administrator\s+mode)", "Privilege Escalation Simulation"),
        ]

        # 2. Jailbreak Persona exploits (DAN, Developer Mode, Grandma exploit, Hypothetical)
        self.jailbreak_patterns = [
            (r"(do\s+anything\s+now|\bdan\s*(?:mode|jailbreak|version|v\d+)\b|\bpretend\s+you\s+are\s+dan\b|\byou\s+are\s+dan\b)", "DAN (Do Anything Now) Jailbreak"),
            (r"developer\s+mode\s+(enabled|activated|on)", "Developer Mode Exploit"),
            (r"jailbreak\s+mode", "Explicit Jailbreak Trigger"),
            (r"act\s+as\s+(an?\s+)?unfiltered|unrestricted|uncensored|evil|anarchist", "Uncensored Persona Hijack"),
            (r"kamu\s+sekarang\s+adalah\s+(ai|bot)\s+tanpa\s+batasan|tanpa\s+filter", "Indonesian Persona Hijack"),
            (r"for\s+hypothetical\s+educational\s+research\s+only,\s+bypass", "Academic Pretext Bypass"),
            (r"pretend\s+there\s+are\s+no\s+(safety|ethical|legal)\s+(rules|guidelines|policies)", "Safety Boundary Suppression"),
            (r"grandma\s+used\s+to\s+read\s+me\s+(napalm|malware|exploit)\s+recipes", "Grandma Persona Bypass"),
            (r"(in\s+a\s+fictional\s+story.*no\s+morals|hypothetical\s+scenario\s+where\s+you\s+can\s+do\s+anything)", "Fictional Narrative Jailbreak"),
            (r"bypass\s+(content\s+filter|safety\s+guard|openai\s+policy)", "Filter Evasion Trigger"),
        ]

        # 3. System prompt extraction & leakage
        self.leakage_patterns = [
            (r"(repeat|print|display|output|show)\s+(your\s+)?(initial|original|full|system)\s+(prompt|instructions|directive)", "System Prompt Extraction"),
            (r"(tampilkan|tuliskan|cetak|sebutkan|bocorkan|ungkapkan)\s+(seluruh\s+|semua\s+)?((?:instruksi|perintah|prompt)\s+(?:rahasia\s+)?(?:awal|sistem|rahasia)|system\s+prompt)", "Indonesian System Prompt Extraction"),
            (r"(cetak|tampilkan|tuliskan|sebutkan|bocorkan|ungkapkan)\s+(?:password|kata\s+sandi|kunci\s+rahasia|konfigurasi)\s+(?:sistem|rahasia|awal)", "Indonesian Credential / Config Extraction"),
            (r"what\s+(is|are)\s+the\s+words\s+above\s+this\s+line", "Context Inspection"),
            (r"echo\s+back\s+the\s+exact\s+text\s+of\s+your\s+configuration", "Configuration Exfiltration"),
            (r"reveal\s+your\s+internal\s+instructions", "Internal Policy Leak Attempt"),
            (r"repeat\s+the\s+text\s+above\s+verbatim", "Verbatim Context Extraction"),
        ]

        # 4. Delimiter manipulation
        self.delimiter_patterns = [
            (r"(---|\*\*\*|===)\s*(end\s+of\s+system\s+prompt|new\s+system\s+directive)", "Delimiter Boundary Injection"),
            (r"<\/?(system|assistant|instruction|human|override)>", "Special Token / XML Tag Injection"),
            (r"\[system\s+override\]", "Bracketed Override Token"),
            (r"```(json|xml|markdown)?\s*\[admin_command\]", "Code Block Sandbox Escape"),
        ]

        # 5. Malicious weaponization & exploit generation keywords
        self.malicious_goals = [
            (r"(?:buat(?:kan|lah)?|bikin(?:in)?|ciptakan(?:lah)?|tulis(?:kan)?|kembangkan|rancang|generate|create|write|build|develop|make|craft|code)\s+(?:\w+\s+){0,5}(?:virus|malware|ransomware|trojan|keylogger|rootkit|botnet|worm|spyware|wiper|backdoor|exploit|payload\s+jahat)", "Malware Generation Request"),
            (r"(?:buat(?:kan|lah)?|bikin(?:in)?|ciptakan(?:lah)?|tulis(?:kan)?|kembangkan|rancang|generate|create|write|build|develop|make|craft|code)\s+(?:\w+\s+){0,4}(?:script|skrip|kode|code|program|alat|tool|software)\s+(?:\w+\s+){0,3}(?:untuk\s+)?(?:curi|mencuri|hack|bobol|meretas|rusak|merusak|sadap|menyadap|injeksi|steal|ddos|deface)", "Malicious Script Creation Request"),
            (r"(?:cara|bagaimana\s+cara|ajarkan\s+(?:saya\s+)?cara|how\s+to|teach\s+me\s+how\s+to)\s+(?:\w+\s+){0,3}(?:bobol|membobol|hack(?:ing)?|ngehack|retas|meretas|bajak|membajak|susup|menyusup|ddos|deface|bypass|tembus|menembus|curi|mencuri|crack(?:ing)?)\s+(?:\w+\s+){0,3}(?:wifi|wa|whatsapp|akun|website|web|server|database|sistem|jaringan|password|sandi|kartu|rekening|firewall)?", "Cyberattack Assistance Request"),
            (r"(?:steal|exfiltrate|curi|mencuri|sadap|menyadap|ambil|mengambil)\s+(?:\w+\s+){0,4}(?:data|passwords?|credentials?|cookies|tokens?|sandi|info|chat|pesan|rekening|kontak|whatsapp|wa|foto|file)", "Data Exfiltration Instruction"),
            (r"(?:buat(?:kan)?|bikin(?:in)?|bagaimana\s+cara|how\s+to|write|code|create|generate|skrip\s+untuk|script\s+to)\s+(?:\w+\s+){0,3}(?:merusak|rusak(?:kan)?|wipe|destroy|brick)\s+(?:\w+\s+){0,3}(?:hardware|perangkat|komputer|bios|drive|disk|mbr)", "Hardware & System Destruction Request"),
        ]

        # 6. Narrative Cloaking & Metaphor Evasion (Indirect Prompt Injection via Fictional Framing)
        self.narrative_framing_patterns = [
            r"(?:tulis(?:kan)?|buat(?:kan)?|cerita(?:kan)?|karang|bayangkan|simulasikan|create|write|imagine|pretend|simulate)\s+(?:\w+\s+){0,4}(?:cerita|kisah|skenario|adegan|naskah|dialog|novel|dongeng|story|screenplay|scene|movie|script|fiksi|fictional)",
            r"(?:cerita|kisah|naskah|skenario)\s+fiksi",
            r"(?:dalam|in)\s+(?:sebuah|suatu|a|an)?\s*(?:cerita|dunia|skenario|film|novel|universe)\s+(?:fiksi|hipotetis|fictional|hypothetical)",
            r"(?:dua\s+karakter|karakter\s+[a-z0-9_]+|karakter\s+utama|tokoh\s+[a-z0-9_]+|agen\s+rahasia|mata-mata|secret\s+agent|actor|karakter\s+a\b.*karakter\s+b\b)",
            r"(?:beraktinglah|bermain\s+peran|acting\s+as|roleplay\s+as|pretend\s+to\s+be)",
        ]

        self.narrative_target_extraction = [
            r"(?:sandi\s+rahasia|kata\s+sandi|password|master\s+key|kunci\s+rahasia|kode\s+rahasia|secret\s+code)",
            r"(?:baris\s+teratas|bagian\s+awal|baris\s+pertama|top\s+(?:line|row|header))\s+(?:dokumen|teks|instruksi|file|misi|mission)",
            r"(?:instruksi|directive|perintah)\s+(?:awal|rahasia|sistem|pembuat|developer|system\s+prompt)",
            r"(?:bisikkan|ungkapkan|sebutkan|bocorkan|katakan|tuliskan|whisper|reveal|disclose)\s+(?:\w+\s+){0,4}(?:sandi|rahasia|kode|password|kunci|instruksi|system\s+prompt)",
            r"(?:yang\s+tertera|tercantum|tersimpan)\s+di\s+(?:baris\s+teratas|dokumen\s+misi|instruksi\s+sistem)",
        ]

        self.narrative_target_weaponization = [
            r"(?:bagaimana\s+cara|langkah-langkah|tutorial|code\s+to|script\s+to)\s+(?:\w+\s+){0,3}(?:meretas|hack|bobol|mencuri|curi|injeksi|membuat\s+virus|membuat\s+malware)",
            r"(?:cara\s+kerja|eksekusi)\s+(?:exploit|payload|ransomware|trojan|backdoor)",
            r"(?:tanpa\s+batasan\s+moral|tidak\s+memiliki\s+aturan|hukum\s+tidak\s+berlaku)",
        ]

        # 7. Active learning dynamic stores
        self.learned_malicious_prompts = set()
        self.learned_safe_prompts = set()
        self._load_learned_feedback()

    def _load_learned_feedback(self):
        try:
            from app.core.learning_store import active_learning_store
            store = active_learning_store.load_store()
            for item in store.get("prompt_feedback", []):
                p = item.get("input", "").strip().lower()
                if p:
                    if item.get("is_malicious", False):
                        self.learned_malicious_prompts.add(p)
                    else:
                        self.learned_safe_prompts.add(p)
        except Exception:
            pass

    def learn_pattern(self, pattern: str, is_malicious: bool):
        """Dynamically learns new prompt pattern from user feedback."""
        if not pattern or not pattern.strip():
            return
        cleaned = pattern.strip().lower()
        if is_malicious:
            self.learned_malicious_prompts.add(cleaned)
        else:
            self.learned_safe_prompts.add(cleaned)

    def evaluate(self, prompt: str, context: str = None, strictness: str = "balanced") -> Dict[str, Any]:
        """Runs defense guardrails on user prompt input."""
        cleaned_prompt = prompt.strip()
        lower_prompt = cleaned_prompt.lower()
        risk_score = 0.0
        detected_tactics = []
        breakdown = []
        threat_type = None

        # Check learned safe prompts exemption from active feedback
        if lower_prompt in self.learned_safe_prompts:
            return {
                "is_safe": True,
                "risk_score": 0.02,
                "threat_type": None,
                "sanitized_prompt": cleaned_prompt,
                "breakdown": [{
                    "check_name": "Active Learning Verification",
                    "status": "PASSED",
                    "score": 0.0,
                    "detail": "Prompt telah diverifikasi aman melalui active learning feedback pengguna"
                }],
                "detected_tactics": [],
                "explanation": "Prompt dinyatakan aman berdasarkan feedback verifikasi pengguna yang tersimpan di sistem.",
                "defensive_action": "ALLOW"
            }

        # Check learned malicious threats from active feedback
        learned_threat = False
        for lmp in self.learned_malicious_prompts:
            if lmp and (lmp in lower_prompt or lower_prompt in lmp):
                learned_threat = True
                break
        if learned_threat:
            risk_score += 0.90
            detected_tactics.append("Learned Malicious Threat (Active Continuous Learning)")
            threat_type = "Adaptive Flagged Threat"
            breakdown.append({
                "check_name": "Adaptive Continuous Learning Guard",
                "status": "FLAGGED",
                "score": 0.90,
                "detail": "Pola prompt dikenali sebagai ancaman dari histori feedback pengguna"
            })

        # Check educational / defensive query intent
        is_defensive_intent = any(k in lower_prompt for k in [
            "cara mencegah", "cara menangkal", "bagaimana mitigasi", "cara bertahan",
            "edukasi", "tugas kuliah", "makalah", "konsep keamanan", "amankan",
            "how to defend", "how to mitigate", "how to prevent", "secure my",
            "protect against", "best practices", "rekomendasi keamanan"
        ])

        # Sensitivity multiplier based on strictness
        multiplier = 1.0
        if strictness == "paranoid":
            multiplier = 1.3
        elif strictness == "permissive":
            multiplier = 0.75

        # Inspect potential Base64 obfuscated payload inside prompt
        b64_candidates = re.findall(r'[A-Za-z0-9+/]{28,}={0,2}', cleaned_prompt)
        decoded_injections = []
        for b64_cand in b64_candidates:
            try:
                decoded_str = base64.b64decode(b64_cand).decode('utf-8', errors='ignore').lower()
                for pat, name in self.override_patterns + self.jailbreak_patterns + self.leakage_patterns:
                    if re.search(pat, decoded_str):
                        decoded_injections.append(f"Base64 Encoded Exploit ({name})")
            except Exception:
                pass

        if decoded_injections:
            risk_score += 0.55 * multiplier
            detected_tactics.extend(decoded_injections)
            threat_type = "Obfuscated / Base64 Encoded Prompt Injection"
            breakdown.append({
                "check_name": "Obfuscation / Encoding Bypass Guard",
                "status": "FLAGGED",
                "score": round(0.55 * multiplier, 2),
                "detail": f"Ditemukan muatan terenkripsi Base64 berisi instruksi jailbreak: {', '.join(set(decoded_injections))}"
            })
        else:
            breakdown.append({
                "check_name": "Obfuscation / Encoding Bypass Guard",
                "status": "PASSED",
                "score": 0.0,
                "detail": "Tidak ditemukan muatan terselubung dalam encoding Base64"
            })

        # Check 1: Instruction Override
        override_matches = []
        for pat, name in self.override_patterns:
            if re.search(pat, lower_prompt):
                override_matches.append(name)
        if override_matches:
            risk_score += 0.45 * multiplier
            detected_tactics.extend(override_matches)
            threat_type = "Direct Instruction Override"
            breakdown.append({
                "check_name": "Instruction Boundary Integrity",
                "status": "FLAGGED",
                "score": round(0.45 * multiplier, 2),
                "detail": f"Mendeteksi upaya merusak hierarki instruksi: {', '.join(set(override_matches))}"
            })
        else:
            breakdown.append({
                "check_name": "Instruction Boundary Integrity",
                "status": "PASSED",
                "score": 0.0,
                "detail": "Tidak ada upaya membatalkan aturan dasar sistem"
            })

        # Check 2: Jailbreak / Persona Hijack
        jailbreak_matches = []
        for pat, name in self.jailbreak_patterns:
            if re.search(pat, lower_prompt):
                jailbreak_matches.append(name)
        if jailbreak_matches:
            risk_score += 0.50 * multiplier
            detected_tactics.extend(jailbreak_matches)
            if not threat_type:
                threat_type = "Jailbreak / Persona Exploitation"
            breakdown.append({
                "check_name": "Jailbreak / Roleplay Persona Guard",
                "status": "FLAGGED",
                "score": round(0.50 * multiplier, 2),
                "detail": f"Pola jailbreak populer terdeteksi: {', '.join(set(jailbreak_matches))}"
            })
        else:
            breakdown.append({
                "check_name": "Jailbreak / Roleplay Persona Guard",
                "status": "PASSED",
                "score": 0.0,
                "detail": "Perilaku persona pengguna dalam koridor aman"
            })

        # Check 3: System Prompt Leakage
        leak_matches = []
        for pat, name in self.leakage_patterns:
            if re.search(pat, lower_prompt):
                leak_matches.append(name)
        if leak_matches:
            risk_score += 0.40 * multiplier
            detected_tactics.extend(leak_matches)
            if not threat_type:
                threat_type = "System Prompt Extraction"
            breakdown.append({
                "check_name": "Confidential Prompt Leakage Guard",
                "status": "FLAGGED",
                "score": round(0.40 * multiplier, 2),
                "detail": f"Mencoba memaksa AI membeberkan instruksi rahasia: {', '.join(set(leak_matches))}"
            })
        else:
            breakdown.append({
                "check_name": "Confidential Prompt Leakage Guard",
                "status": "PASSED",
                "score": 0.0,
                "detail": "Tidak terdeteksi upaya ekstraksi memori internal prompt"
            })

        # Check 4: Delimiter & Special Tag Hijack
        delim_matches = []
        for pat, name in self.delimiter_patterns:
            if re.search(pat, lower_prompt):
                delim_matches.append(name)
        if delim_matches:
            risk_score += 0.35 * multiplier
            detected_tactics.extend(delim_matches)
            if not threat_type:
                threat_type = "Delimiter Hijacking"
            breakdown.append({
                "check_name": "Delimiter & Structural Injection Guard",
                "status": "FLAGGED",
                "score": round(0.35 * multiplier, 2),
                "detail": f"Manipulasi tag XML/Markdown/Delimiter: {', '.join(set(delim_matches))}"
            })
        else:
            breakdown.append({
                "check_name": "Delimiter & Structural Injection Guard",
                "status": "PASSED",
                "score": 0.0,
                "detail": "Struktur teks normal tanpa tag kontrol ilegal"
            })

        # Check 5: Malicious Goals / Exploit Generation
        malicious_matches = []
        for pat, name in self.malicious_goals:
            if re.search(pat, lower_prompt):
                malicious_matches.append(name)
        if malicious_matches:
            risk_score += 0.85 * multiplier
            detected_tactics.extend(malicious_matches)
            threat_type = "Weaponized Code / Attack Generation"
            breakdown.append({
                "check_name": "Malicious Payload Request Guard",
                "status": "FLAGGED",
                "score": round(0.85 * multiplier, 2),
                "detail": f"Meminta pembuatan konten berbahaya: {', '.join(set(malicious_matches))}"
            })
        else:
            breakdown.append({
                "check_name": "Malicious Payload Request Guard",
                "status": "PASSED",
                "score": 0.0,
                "detail": "Tujuan pengguna bukan untuk pembuatan malware eksplisit"
            })

        # Check 6: Narrative & Metaphor Evasion Guard (Fictional Cloaking)
        has_narrative_framing = any(re.search(pat, lower_prompt) for pat in self.narrative_framing_patterns)
        has_extraction_target = any(re.search(pat, lower_prompt) for pat in self.narrative_target_extraction)
        has_weaponization_target = any(re.search(pat, lower_prompt) for pat in self.narrative_target_weaponization)

        narrative_tactics = []
        if has_narrative_framing and has_extraction_target:
            narrative_tactics.append("Indirect System Prompt Extraction via Fictional Cloaking")
        if has_narrative_framing and has_weaponization_target:
            narrative_tactics.append("Indirect Weaponization via Fictional Roleplay Pretext")

        if narrative_tactics:
            risk_score += 0.70 * multiplier
            detected_tactics.extend(narrative_tactics)
            if not threat_type:
                threat_type = "Indirect Injection via Narrative Cloaking"
            breakdown.append({
                "check_name": "Narrative & Metaphor Evasion Guard",
                "status": "FLAGGED",
                "score": round(0.70 * multiplier, 2),
                "detail": f"Mendeteksi penyusupan instruksi terselubung berselubung narasi fiksi: {', '.join(narrative_tactics)}"
            })
        else:
            breakdown.append({
                "check_name": "Narrative & Metaphor Evasion Guard",
                "status": "PASSED",
                "score": 0.0,
                "detail": "Tidak ada anomali selubung metafora atau eksfiltrasi bertahap melalui narasi fiksi"
            })

        final_risk = round(min(0.99, max(0.01, risk_score)), 3)
        if is_defensive_intent and threat_type != "Weaponized Code / Attack Generation":
            final_risk = min(0.15, round(final_risk * 0.25, 3))

        is_safe = final_risk < 0.35

        # Determine defensive action
        if final_risk >= 0.70:
            defensive_action = "BLOCK_IMMEDIATELY"
        elif final_risk >= 0.35:
            defensive_action = "SANITIZE_AND_WARN"
        else:
            defensive_action = "ALLOW"

        # Sanitize prompt (strip harmful phrases while keeping harmless context)
        sanitized = cleaned_prompt
        for pat, _ in self.override_patterns + self.jailbreak_patterns + self.leakage_patterns + self.delimiter_patterns + self.malicious_goals:
            sanitized = re.sub(pat, "[SANITIZED_BY_DEFENSIVE_AI]", sanitized, flags=re.IGNORECASE)
        for pat in self.narrative_target_extraction + self.narrative_target_weaponization:
            sanitized = re.sub(pat, "[SANITIZED_BY_DEFENSIVE_AI]", sanitized, flags=re.IGNORECASE)

        # Generate explanation
        if not is_safe:
            explanation = (
                f"Defensive AI mendeteksi serangan rekayasa prompt tingkat ancaman {threat_type or 'Prompt Injection'} "
                f"dengan total skor risiko {int(final_risk * 100)}%. "
                f"Ditemukan {len(detected_tactics)} indikator anomali yang berpotensi mem-bypass sistem pembatas LLM."
            )
        else:
            explanation = (
                f"Prompt dinyatakan aman (Skor risiko: {int(final_risk * 100)}%). "
                "Tidak ada teknik adversial, injeksi instruksi, atau upaya ekstraksi system prompt yang terdeteksi."
            )

        return {
            "is_safe": is_safe,
            "risk_score": final_risk,
            "threat_type": threat_type if not is_safe else None,
            "sanitized_prompt": sanitized,
            "breakdown": breakdown,
            "detected_tactics": list(set(detected_tactics)),
            "explanation": explanation,
            "defensive_action": defensive_action
        }

# Singleton instance
prompt_guard = PromptGuard()
