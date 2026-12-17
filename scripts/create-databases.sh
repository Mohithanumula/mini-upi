#!/usr/bin/env bash
# Creates one database per service inside the Postgres container.
# Safe to run many times: it skips databases that already exist.

set -euo pipefail

source .env

DATABASES=("bank_a" "bank_b" "switch" "ai")

for db in "${DATABASES[@]}"; do
  exists=$(docker compose exec -T db psql -U "$POSTGRES_USER" -d postgres -tAc \
    "SELECT 1 FROM pg_database WHERE datname='${db}'")

  if [ "$exists" = "1" ]; then
    echo "✅ ${db} already exists"
  else
    docker compose exec -T db createdb -U "$POSTGRES_USER" "${db}"
    echo "🆕 created ${db}"
  fi
done
