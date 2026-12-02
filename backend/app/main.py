import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.api.routes_phishing import router as phishing_router
from app.api.routes_promptguard import router as promptguard_router
from app.api.routes_ids import router as ids_router
from app.api.routes_payload import router as payload_router
from app.api.routes_evaluation import router as evaluation_router
from app.api.routes_advisor import router as advisor_router
from app.api.routes_learning import router as learning_router

app = FastAPI(
    title="AegisAI - Autonomous Defensive AI Platform",
    description="Sistem Pertahanan Keamanan Informasi Berbasis AI (Defensive AI) - Final Project UAS Keamanan Informasi Universitas Siliwangi",
    version="1.0.0"
)

# Strict CORS for local defensive testing
allowed_origins_env = os.environ.get(
    "ALLOWED_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000,http://127.0.0.1:3000,http://localhost:8000,http://127.0.0.1:8000,http://localhost,http://127.0.0.1"
)
allowed_origins = [orig.strip() for orig in allowed_origins_env.split(",") if orig.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(phishing_router, prefix="/api")
app.include_router(promptguard_router, prefix="/api")
app.include_router(ids_router, prefix="/api")
app.include_router(payload_router, prefix="/api")
app.include_router(evaluation_router, prefix="/api")
app.include_router(advisor_router, prefix="/api")
app.include_router(learning_router, prefix="/api")

@app.get("/api/info")
def platform_info():
    return {
        "platform": "AegisAI Defensive Security Suite",
        "academic_context": {
            "institution": "Universitas Siliwangi",
            "course": "Keamanan Informasi (KP70065004)",
            "topic": "Topik 1 — Defensive AI",
            "semester": "Ganjil 2026/2027"
        },
        "status": "Operational",
        "defensive_modules": [
            "Phishing & Malicious URL Inspector (NLP + Lexical Heuristics)",
            "LLM Prompt Injection & Jailbreak Firewall (Guardrail Defense)",
            "Network & Server Log Anomaly IDS (Isolation Forest + Signature Engine)",
            "Static Script & Payload Threat Inspector (Shannon Entropy + ATT&CK Mapping)",
            "Model Evaluation & Error Case Analysis (Precision, Recall, F1, FP/FN)",
            "Interactive AI Security Advisor (Incident Response & Mitigations)"
        ]
    }

@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "models_loaded": {
            "phishing_detector": True,
            "prompt_guard": True,
            "ids_anomaly_engine": True,
            "payload_inspector": True,
            "metrics_engine": True
        }
    }

# Mount frontend production build if available
frontend_dist = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "frontend", "dist"))
if os.path.exists(frontend_dist):
    app.mount("/", StaticFiles(directory=frontend_dist, html=True), name="static")

