# SPEC — Lab 02: Lakehouse

Status: **specification only**. No implementation yet.

## Goal

Build a local lakehouse with MinIO, Iceberg, Trino, and dbt, including transformations, tests, docs, and a rebuild-from-raw check.

## Non-goals

- Real AWS Athena or Glue.
- Production-scale data or multi-user security.
- Multi-tenant IAM or fine-grained access control.
- Replacing Trino with the AWS Emulator's SQL engine.

## Architecture

```mermaid
flowchart LR
  RAW[("Raw Parquet")] --> ING["Ingest"]
  ING --> MINIO[("MinIO S3")]
  MINIO --> ICE["Iceberg tables"]
  ICE --> TRINO["Trino"]
  TRINO --> DBT["dbt"]
  DBT --> STG["Staging"]
  STG --> MART[("Marts")]
  DBT --> TEST["dbt tests + docs"]
  PG[("Postgres metastore")] --- TRINO
```

## Locked decisions

- MinIO is the S3 data plane.
- Trino + Iceberg provide the lakehouse query layer.
- `dbt-trino` is the primary adapter; `dbt-duckdb` is optional for fast local iteration.
- No real customer data; use synthetic data.
- Pin image digests and Python/dbt versions.

## Repository structure to create

```text
.
├── docker-compose.yml
├── .env.example
├── Makefile
├── dbt/
│   ├── dbt_project.yml
│   ├── profiles.yml
│   ├── packages.yml
│   ├── models/
│   │   ├── staging/
│   │   └── marts/
│   ├── tests/
│   ├── macros/
│   └── docs/
├── minio/
│   └── buckets.sh
├── trino/
│   └── catalog/
├── postgres/
│   └── init.sql
├── iceberg/
│   └── README.md
├── seed/
│   ├── generate_data.py
│   └── README.md
├── tests/
│   ├── test_trino.py
│   ├── test_dbt.py
│   └── test_quality_gate.py
└── docs/
    ├── design.md
    └── versions.md
```

## Runtime contract

| Service | Required behavior |
|---|---|
| MinIO | Buckets `raw`, `staging`, `curated`; health `/minio/health/live`; port `9000` (API), `9001` (console) |
| PostgreSQL | Database `metastore`; port `5432`; credentials from env only |
| Trino | Iceberg catalog; port `8080`; health `/v1/info` |
| Iceberg catalog | Choose **Nessie** by default (Lakekeeper acceptable); record the decision |
| dbt | `dbt-trino` pinned; profiles point to Trino; no committed credentials |

## Data model

Use a small synthetic dataset:

- `raw_customers`
- `raw_orders`

Transform to:

- `stg_customers`
- `stg_orders`
- `fct_orders`
- `dim_customers`
- `mart_daily_revenue`

Required tests:

- `unique` on `order_id`
- `not_null` on keys
- `accepted_values` for status
- `relationships` from orders to customers

## Implementation tasks

1. Pin MinIO, PostgreSQL, Trino, Iceberg catalog, and dbt versions.
2. Create Compose services with health checks and volumes.
3. Create MinIO buckets.
4. Configure Iceberg catalog and Trino catalog.
5. Generate synthetic data with `seed/generate_data.py` (small, deterministic, synthetic).
6. Load raw Parquet into MinIO.
7. Create Iceberg tables from raw files.
8. Create dbt project, sources, staging, and marts.
9. Add dbt tests and docs.
10. Add a negative data-quality case (duplicate `order_id`) that fails.
11. Add teardown/rebuild verification.
12. Document catalog choice and known limitations.

## Test plan

| Test | Expected result |
|---|---|
| `SELECT 1` in Trino | Works |
| Create Iceberg table | Works |
| Query raw/staging tables | Expected row counts |
| `dbt build` | Passes |
| `dbt test` | Passes |
| `dbt docs generate` | Documentation generated |
| Duplicate `order_id` | dbt test fails |
| Teardown and rebuild | Same model row counts |
| Secret scan | No credentials in repo |

## Definition of done

- `make up` brings up MinIO, Postgres, Iceberg catalog, and Trino.
- `dbt build` and `dbt test` pass.
- `dbt docs` can be generated.
- A negative quality test fails intentionally.
- Rebuild from raw reproduces the marts.
- README documents versions, catalog choice, and limitations.

## Open decisions for the implementer

- Nessie vs Lakekeeper for the Iceberg REST catalog.
- Trino and Iceberg versions compatible with the chosen catalog.
- Whether to include dbt-duckdb in the first iteration or as a follow-up.
- Partitioning strategy for `fct_orders` (daily vs none for MVP).

## References

- `AGENTS.md`
- `docs/handoff.md`
- `docs/decisions/0003-control-data-plane.md`
- Trino, Iceberg, dbt-trino documentation.
