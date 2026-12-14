#!/usr/bin/env bash
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"

wait_for() {
  local name="$1"
  shift
  for _ in $(seq 1 90); do
    if "$@" >/dev/null 2>&1; then
      echo "ready: $name"
      return 0
    fi
    sleep 1
  done
  echo "timeout waiting for $name" >&2
  exit 1
}

wait_for "seaweedfs" curl -s -o /dev/null http://127.0.0.1:8333/
wait_for "postgres" docker compose exec -T postgres pg_isready -U "${POSTGRES_USER:-nessie}" -d "${POSTGRES_DB:-nessie}"
wait_for "nessie" curl -fsS http://127.0.0.1:19120/iceberg/v1/config
wait_for "trino" curl -fsS http://127.0.0.1:8080/v1/info
