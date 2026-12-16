#!/usr/bin/env bash

# Restauration d'une sauvegarde PostgreSQL
# Usage :
# ./scripts/db-restore.sh backups/xxxx.sql

set -euo pipefail

FILE="${1:?Usage : ./scripts/db-restore.sh <fichier.sql>}"

[ -f "$FILE" ] || {
  echo "Fichier introuvable : $FILE"
  exit 1
}

if [ -f .env ]; then
  set -a
  . ./.env
  set +a
fi

: "${POSTGRES_USER:?POSTGRES_USER manquant (fichier .env)}"
: "${POSTGRES_DB:?POSTGRES_DB manquant (fichier .env)}"

docker compose exec -T postgres \
  psql \
  -v ON_ERROR_STOP=1 \
  -q \
  -U "$POSTGRES_USER" \
  -d "$POSTGRES_DB" < "$FILE"

echo "Restauration OK depuis $FILE"