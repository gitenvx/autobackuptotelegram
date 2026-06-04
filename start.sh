#!/bin/bash

echo "==================================================="
echo "  Memeriksa Virtual Environment (Python VENV)"
echo "==================================================="

if [ ! -d "venv" ]; then
    echo "[!] VENV tidak ditemukan. Membuat Virtual Environment baru..."
    python3 -m venv venv
else
    echo "[OK] VENV sudah ada."
fi

echo ""
echo "==================================================="
echo "  Mengaktifkan Virtual Environment"
echo "==================================================="
source venv/bin/activate

echo ""
echo "==================================================="
echo "  Menginstal/Memperbarui Requirements"
echo "==================================================="
pip install -r requirements.txt

echo ""
echo "==================================================="
echo "  Menjalankan Bot..."
echo "==================================================="
python3 bot.py
