#!/usr/bin/env bash
# Démo complète : réservation -> QR -> validation -> double scan refusé -> faux QR refusé
# Usage : ./scripts/demo.sh [BOOKING_URL] [VALIDATION_URL]
set -euo pipefail
B=${1:-http://localhost:8001}
V=${2:-http://localhost:8002}
D=$(date -d tomorrow +%F 2>/dev/null || date -v+1d +%F)
JSON='Content-Type: application/json'

echo "== 1. Création d'une réservation"
BODY=$(cat <<JSON_END
{"passenger_name": "Amine Benali", "passenger_email": "amine@example.com",
 "origin": "Alger Centre", "destination": "Bab Ezzouar", "travel_date": "$D"}
JSON_END
)
R=$(curl -s -X POST "$B/bookings" -H "$JSON" -d "$BODY")
echo "$R"
PY=$(command -v python || command -v python3)   # "python" dans un venv (Windows et Linux)
QR=$(echo "$R" | "$PY" -c "import sys,json;print(json.load(sys.stdin)['qr_payload'])")
TID=$(echo "$QR" | cut -d: -f2)

echo "== 2. Téléchargement du QR -> ticket.png"
curl -s -o ticket.png "$B/bookings/$TID/qr" && echo "ticket.png enregistré"

scan() {  # $1 = contenu du QR, $2 = portique
  curl -s -X POST "$V/validate" -H "$JSON" \
       -d "{\"qr_payload\": \"$1\", \"gate_id\": \"$2\"}"
  echo
}

echo "== 3. Premier scan (doit être ACCEPTED)";     scan "$QR" GATE-01
echo "== 4. Deuxième scan (doit être ALREADY_USED)"; scan "$QR" GATE-02
echo "== 5. Faux QR (doit être INVALID_QR)";        scan "TKT:$TID:0000000000" GATE-01

echo "== 6. Statistiques"
curl -s "$V/stats"; echo
