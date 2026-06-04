@echo off
title Telegram Auto Backup Bot

echo ===================================================
echo   Memeriksa Virtual Environment (Python VENV)
echo ===================================================
if not exist "venv\Scripts\activate.bat" (
    echo [!] VENV tidak ditemukan. Membuat Virtual Environment baru...
    python -m venv venv
) else (
    echo [OK] VENV sudah ada.
)

echo.
echo ===================================================
echo   Mengaktifkan Virtual Environment
echo ===================================================
call venv\Scripts\activate.bat

echo.
echo ===================================================
echo   Menginstal/Memperbarui Requirements
echo ===================================================
pip install -r requirements.txt

echo.
echo ===================================================
echo   Menjalankan Bot...
echo ===================================================
python bot.py

echo.
pause
