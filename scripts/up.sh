#!/usr/bin/env bash
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"

bash scripts/render-config.sh

docker compose build seed dbt
docker compose up -d

bash scripts/wait-for-services.sh
