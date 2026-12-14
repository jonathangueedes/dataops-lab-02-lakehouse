#!/usr/bin/env bash
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"

mkdir -p .runtime/trino/catalog

s3_access="${S3_ACCESS_KEY:-admin}"
s3_secret="${S3_SECRET_KEY:-secret}"

sed \
  -e "s|__S3_ACCESS_KEY__|${s3_access}|g" \
  -e "s|__S3_SECRET_KEY__|${s3_secret}|g" \
  trino/catalog/iceberg.properties.tpl \
  > .runtime/trino/catalog/iceberg.properties

chmod 0644 .runtime/trino/catalog/iceberg.properties
