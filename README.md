# DataOps Lab 02 — Lakehouse

[![Status](https://img.shields.io/badge/status-implemented-brightgreen)](#)
[![Part of dataops](https://img.shields.io/badge/part%20of-dataops-blue)](https://github.com/jonathangueedes/dataops)

> **Status:** implemented. SeaweedFS replaces MinIO because official MinIO images are no longer
> distributed. Part of the [dataops](https://github.com/jonathangueedes/dataops) platform.

## Goal

Build a local lakehouse with an S3-compatible store, Iceberg, Trino, and dbt, including tests,
docs, and a rebuild-from-raw check.

## Architecture

```mermaid
flowchart LR
  RAW[("SeaweedFS raw")] --> ICE["Iceberg / Nessie REST"]
  ICE --> TRINO["Trino"]
  TRINO --> DBT["dbt"]
  DBT --> MART[("analytics marts")]
  DBT --> TEST["dbt tests + quality gate"]
```

## Quickstart

```bash
make up     # render Trino catalog config, start services, wait for health
make test   # seed raw data, dbt build/docs, pytest smoke + quality gate
make down   # stop services and remove volumes
```

Manual steps:

```bash
make seed
make dbt-build
```

## Data model

- Raw: `raw.raw_customers` (5 rows), `raw.raw_orders` (10 rows).
- Staging: `analytics.stg_customers`, `analytics.stg_orders`.
- Marts: `analytics.fct_orders`, `analytics.dim_customers`, `analytics.mart_daily_revenue`.
- Tests: `unique`, `not_null`, `accepted_values`, `relationships`, and a singular duplicate-order gate.

## Tests

| Test | Expected result |
|---|---|
| `SELECT 1` in Trino | Works |
| Raw Iceberg row counts | 5 customers, 10 orders |
| Mart row counts | 10 orders, 5 customers, 6 revenue days |
| `dbt build` / `dbt test` | All 19 nodes pass |
| `dbt docs generate` | `target/catalog.json` produced |
| Duplicate `order_id` | Singular gate fails; after cleanup it passes |

## Limitations

- `network_mode: host` is used because the workstation's firewalld blocks custom Docker bridges.
  Services listen on localhost ports. Keep them private.
- Nessie auth/authz is disabled and uses JDBC2 with PostgreSQL. Do not expose it outside localhost.
- MinIO is unavailable upstream; SeaweedFS is the S3-compatible data plane.
- Local lab credentials only; no real AWS credentials or customer data.
- Nessie requires AWS credentials in its environment to write Iceberg snapshot metadata.
- PyArrow tables need `PARQUET:field_id` metadata for Iceberg schema conversion.

## Links

- [Umbrella repository](https://github.com/jonathangueedes/dataops)
- [Implementation specification](SPEC.md)
- [Design notes](docs/design.md)
- [Versions](docs/versions.md)
- [AWS Emulator evaluation](https://github.com/jonathangueedes/dataops/blob/main/docs/aws-emulator.md)
