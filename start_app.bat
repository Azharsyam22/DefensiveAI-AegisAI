@echo off
title AegisAI - Autonomous Defensive AI Platform
echo =====================================================================
echo    AegisAI - Sistem Pertahanan Keamanan Informasi Berbasis AI
echo    Final Project UAS Keamanan Informasi (KP70065004)
echo    Program Studi Informatika, Universitas Siliwangi
echo =====================================================================
echo.
echo [1/2] Menyiapkan environment backend & frontend...
cd /d "%~dp0"

echo [2/2] Menjalankan server aplikasi di http://127.0.0.1:8000 ...
echo Silakan buka browser Anda di: http://127.0.0.1:8000
echo Tekan CTRL+C untuk menghentikan server.
echo.
python backend\run_server.py
pause
