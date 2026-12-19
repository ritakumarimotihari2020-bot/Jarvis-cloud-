#!/data/data/com.termux/files/usr/bin/bash
set -e
cd "$(dirname "$0")"
if [ ! -f .env ]; then
  echo "Missing .env. Run: cp .env.example .env && nano .env"
  exit 1
fi
python app.py
