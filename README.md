# DataOps Lab 02 — Lakehouse

[![Status](https://img.shields.io/badge/status-shell-lightgrey)](#)
[![Part of dataops](https://img.shields.io/badge/part%20of-dataops-blue)](https://github.com/jonathangueedes/dataops)

> **Status:** shell. This repository contains the structure and architecture only.
> Part of the [dataops](https://github.com/jonathangueedes/dataops) platform.

## Goal

Build a local lakehouse with MinIO, Iceberg, Trino, and dbt, including tests, documentation, and lineage.

## Architecture

```mermaid
flowchart LR
  RAW[("Raw / Parquet")] --> ING["Ingest"]
  ING --> MINIO[("MinIO S3")]
  MINIO --> ICE["Iceberg tables"]
  ICE --> TRINO["Trino"]
  TRINO --> DBT["dbt"]
  DBT --> STG["Staging"]
  STG --> MART[("Marts")]
  DBT --> TEST["dbt tests + docs"]
  PG[("Postgres metastore")] --- TRINO
  TRINO -. "JDBC/HTTP" .-> BI["SQL clients"]
```

## Scope

- MinIO buckets for raw, staging, and curated data.
- Iceberg catalog backed by MinIO.
- Trino catalog and query validation.
- dbt project with staging and marts.
- dbt tests, sources, docs, and lineage.
- `dbt-trino` as the primary adapter.
- `dbt-duckdb` for fast local iteration.

## Repository layout

```text
.
├── dbt/           # dbt project, models, tests, macros
├── minio/         # buckets and seed data
├── trino/         # catalog and configuration
├── postgres/      # metastore
├── tests/         # integration and smoke tests
├── docs/          # design notes and decisions
├── Makefile
├── .env.example
└── README.md
```

## Acceptance criteria

- `dbt build` passes.
- `dbt docs generate` produces the documentation site.
- Trino can query the resulting Iceberg tables.
- A deliberate data quality failure is caught by a dbt test.
- The lab can be torn down and rebuilt from scratch.

## Out of scope

- Real AWS Athena or Glue.
- Production-scale data.
- Multi-user security and fine-grained access control.

## Links

- [Umbrella repository](https://github.com/jonathangueedes/dataops)
- [Lab charter](https://github.com/jonathangueedes/dataops/blob/main/labs/02-lakehouse/README.md)
- [Architecture decision: control plane vs data plane](https://github.com/jonathangueedes/dataops/blob/main/docs/decisions/0003-control-data-plane.md)
