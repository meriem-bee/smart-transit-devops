#!/usr/bin/env bash

# Cree ou met a jour le Secret transit-secret
# Etudiante 5

set -euo pipefail

if [ ! -f .env ]; then
    echo "Fichier .env introuvable"
    exit 1
fi

set -a
. ./.env
set +a

: "${POSTGRES_USER:?}" "${POSTGRES_PASSWORD:?}"
: "${QR_SECRET:?}" "${INTERNAL_API_TOKEN:?}"

kubectl create secret generic transit-secret \
    --from-literal=POSTGRES_USER="$POSTGRES_USER" \
    --from-literal=POSTGRES_PASSWORD="$POSTGRES_PASSWORD" \
    --from-literal=QR_SECRET="$QR_SECRET" \
    --from-literal=INTERNAL_API_TOKEN="$INTERNAL_API_TOKEN" \
    --dry-run=client -o yaml | kubectl apply -f -

kubectl get secret transit-secret

echo "Secret transit-secret pret (valeurs non affichees)"