#!/usr/bin/env bash
# Pokreće cijelu analizu redom. Pokretati iz korijena repozitorija: bash run_all.sh
set -euo pipefail
cd "$(dirname "$0")"

python3 scripts/00_kodiranje_odgovora.py
python3 scripts/01_priprema_i_osnovne_analize.py
python3 scripts/02_detekcija_signala_i_korelacije.py
python3 scripts/04_deskriptivna_statistika.py
python3 scripts/05_dodatne_analize.py
python3 scripts/06_grafovi.py

echo "Gotovo. Rezultati su u mapi results/, a grafovi u mapi figures/."
