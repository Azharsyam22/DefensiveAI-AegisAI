from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

class PhishingCheckRequest(BaseModel):
    url: Optional[str] = Field(None, description="URL to check")
    text: Optional[str] = Field(None, description="Email body or message text to check")
    sender: Optional[str] = Field(None, description="Sender email address")
    subject: Optional[str] = Field(None, description="Email subject line")

class PhishingFeatureItem(BaseModel):
    feature: str
    weight: float
    description: str
    is_suspicious: bool

class PhishingCheckResponse(BaseModel):
    verdict: str  # "SAFE", "SUSPICIOUS", "PHISHING"
    risk_level: str  # "Low", "Medium", "High", "Critical"
    confidence_score: float  # 0.0 - 1.0
    threat_category: str  # "Legitimate", "Credential Harvesting", "Brand Impersonation", "Malicious Redirection", "Urgent Extortion"
    indicators: List[str]
    extracted_features: List[PhishingFeatureItem]
    explanation: str
    remediation: List[str]
    live_probe: Optional[Dict[str, Any]] = None
    ml_model_score: Optional[float] = None
    heuristic_score: Optional[float] = None
    ml_engine_name: Optional[str] = None
    is_whitelist_override: Optional[bool] = False
    whitelist_decision: Optional[str] = None
    whitelist_reason: Optional[str] = None

class PromptGuardRequest(BaseModel):
    prompt: str = Field(..., description="Prompt to evaluate for injection or jailbreak")
    context: Optional[str] = Field(None, description="Optional chatbot context or system prompt")
    strictness: Optional[str] = Field("balanced", description="Sensitivity level: 'permissive', 'balanced', 'paranoid'")

class GuardrailCheckItem(BaseModel):
    check_name: str
    status: str  # "PASSED", "FLAGGED"
    score: float
    detail: str

class PromptGuardResponse(BaseModel):
    is_safe: bool
    risk_score: float  # 0.0 - 1.0
    threat_type: Optional[str] = None  # "Direct Injection", "Jailbreak DAN", "System Leak", "Indirect Injection", None
    sanitized_prompt: str
    breakdown: List[GuardrailCheckItem]
    detected_tactics: List[str]
    explanation: str
    defensive_action: str  # "ALLOW", "SANITIZE_AND_WARN", "BLOCK_IMMEDIATELY"

class LogAnalysisRequest(BaseModel):
    logs: str = Field(..., description="Raw server access logs or Suricata/Zeek format events")
    log_type: Optional[str] = Field("auto", description="Log format: 'auto', 'apache_nginx', 'syslog', 'json'")

class LogEventAnomaly(BaseModel):
    line_number: int
    raw_log: str
    timestamp: str
    source_ip: str
    method: str
    endpoint: str
    status_code: int
    anomaly_score: float
    attack_category: str  # "SQL Injection", "XSS", "Directory Traversal", "Brute Force", "Scanner Probe", "Normal"
    mitigation: str

class LogAnalysisResponse(BaseModel):
    total_analyzed: int
    anomalies_detected: int
    anomaly_ratio: float
    severity_breakdown: Dict[str, int]
    attack_breakdown: Dict[str, int]
    flagged_events: List[LogEventAnomaly]
    defense_summary: str
    recommended_rules: List[str]

class PayloadAnalysisRequest(BaseModel):
    script_content: str = Field(..., description="Code or script content (PowerShell, Bash, Python, JS, etc.)")
    filename: Optional[str] = Field("suspicious_script.txt", description="Filename or script identifier")
    script_type: Optional[str] = Field("auto", description="auto, powershell, bash, python, javascript")

class PayloadAnalysisResponse(BaseModel):
    verdict: str  # "CLEAN", "SUSPICIOUS", "MALICIOUS"
    risk_score: float
    file_type: str
    shannon_entropy: float
    is_entropy_anomalous: bool
    suspicious_patterns: List[str]
    obfuscation_techniques: List[str]
    mitre_attack_mappings: List[Dict[str, str]]
    explanation: str
    mitigation: List[str]
    sha256_hash: Optional[str] = None
    md5_hash: Optional[str] = None

class MetricSet(BaseModel):
    status: Optional[str] = "evaluated"
    is_evaluated: Optional[bool] = True
    model_name: Optional[str] = None
    accuracy: Optional[float] = None
    precision: Optional[float] = None
    recall: Optional[float] = None
    f1_score: Optional[float] = None
    roc_auc: Optional[float] = None
    pr_auc: Optional[float] = None
    recall_at_fpr_0_1pct: Optional[float] = None
    inference_time_ms: Optional[float] = None
    confusion_matrix: Optional[Dict[str, int]] = None
    dataset_name: Optional[str] = None
    dataset_size: Optional[int] = None
    dataset_total_unique: Optional[int] = None
    evaluation_timestamp: Optional[str] = None
    best_model_chosen_by: Optional[str] = None
    description: Optional[str] = None
    models_comparison: Optional[List[Dict[str, Any]]] = None
    system_decomposition: Optional[Dict[str, Any]] = None
    cross_dataset_experiments: Optional[Dict[str, Any]] = None
    feature_ablation_study: Optional[List[Dict[str, Any]]] = None
    dataset_audit: Optional[Dict[str, Any]] = None

class ErrorCaseStudy(BaseModel):
    sample_id: str
    error_type: str  # "False Positive" or "False Negative"
    input_text: str
    ground_truth: str
    model_prediction: str
    root_cause: str
    defensive_remediation: str

class EvaluationDashboardResponse(BaseModel):
    status: Optional[str] = "evaluated"
    evaluation_timestamp: Optional[str] = None
    phishing_metrics: Optional[MetricSet] = None
    prompt_guard_metrics: Optional[MetricSet] = None
    ids_anomaly_metrics: Optional[MetricSet] = None
    false_positives_study: Optional[List[ErrorCaseStudy]] = []
    false_negatives_study: Optional[List[ErrorCaseStudy]] = []
    models_comparison: Optional[List[Dict[str, Any]]] = []
    system_decomposition: Optional[Dict[str, Any]] = None
    cross_dataset_experiments: Optional[Dict[str, Any]] = None
    feature_ablation_study: Optional[List[Dict[str, Any]]] = []
    dataset_audit: Optional[Dict[str, Any]] = None
    shortcut_evidence: Optional[Dict[str, Any]] = None
    whitelist_audit: Optional[Dict[str, Any]] = None
    experiment_matrix: Optional[List[Dict[str, Any]]] = None
    production_model_metadata: Optional[Dict[str, Any]] = None
    third_source_evaluation: Optional[Dict[str, Any]] = None
    key_findings: Optional[Dict[str, Any]] = None
    comparative_analysis: Optional[Dict[str, Any]] = None
    message: Optional[str] = None

class AdvisorChatRequest(BaseModel):
    message: str
    history: Optional[List[Dict[str, str]]] = []
    use_gemini: Optional[bool] = True

class AdvisorChatResponse(BaseModel):
    reply: str
    references: List[str]
    suggested_actions: List[str]
    engine: Optional[str] = "local"
    prompt_guard_warning: Optional[str] = None
    sources_grounding: Optional[List[str]] = []
