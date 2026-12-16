#!/usr/bin/env bash

# Sauvegarde de la base PostgreSQL lancée par Docker Compose — Étudiant 2
# Usage : ./scripts/db-backup.sh
# Résultat : backups/transit_AAAAMMJJ_HHMMSS.sql

set -euo pipefail

# Lire POSTGRES_USER / POSTGRES_DB depuis .env
if [ -f .env ]; then
  set -a
  . ./.env
  set +a
fi

: "${POSTGRES_USER:?POSTGRES_USER manquant (fichier .env)}"
: "${POSTGRES_DB:?POSTGRES_DB manquant (fichier .env)}"

mkdir -p backups

FILE="backups/${POSTGRES_DB}_$(date +%Y%m%d_%H%M%S).sql"

docker compose exec -T postgres \
  pg_dump \
  -U "$POSTGRES_USER" \
  -d "$POSTGRES_DB" \
  --clean \
  --if-exists \
  --no-owner > "$FILE"

echo "Sauvegarde OK : $FILE ($(wc -c < "$FILE") octets)"