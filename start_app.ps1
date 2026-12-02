# AegisAI Defensive Security Platform Starter
Write-Host "=====================================================================" -ForegroundColor Cyan
Write-Host "   AegisAI - Sistem Layanan Defensive AI Keamanan Informasi" -ForegroundColor White
Write-Host "   Final Project UAS Keamanan Informasi (KP70065004)" -ForegroundColor Gray
Write-Host "   Universitas Siliwangi - Ganjil 2026/2027" -ForegroundColor Gray
Write-Host "=====================================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Memulai backend server di http://127.0.0.1:8000 ..." -ForegroundColor Green
Write-Host "Akses web layanan di browser: http://127.0.0.1:8000" -ForegroundColor Yellow
Write-Host "Tekan Ctrl+C untuk berhenti.`n" -ForegroundColor DarkGray

Set-Location -Path $PSScriptRoot
python backend\run_server.py
