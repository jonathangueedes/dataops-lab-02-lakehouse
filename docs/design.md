# Design notes

## Data flow

```mermaid
flowchart LR
  GEN[generate_data.py] -->|Parquet| RAW[("SeaweedFS raw bucket")]
  RAW --> ICE["PyIceberg append via Nessie REST"]
  ICE --> TRINO["Trino Iceberg REST catalog"]
  TRINO --> DBT["dbt models"]
  DBT --> TESTS["dbt tests + singular gate"]
  ICE --> Nessie[("Nessie JDBC2 / PostgreSQL")]
```

## Why SeaweedFS instead of MinIO

The implementation spec chose MinIO as the S3-compatible data plane. During implementation,
MinIO's official images and download endpoints were unavailable (Docker Hub and Quay return
404/410). SeaweedFS is an actively maintained S3-compatible store with a "most complete S3 API"
claim and works with PyIceberg/dbt/Trino through path-style endpoints. It replaces MinIO here;
the S3 API contract and the lab architecture are unchanged.

Rationale recorded here rather than a new ADR in the umbrella because the change is local to
this lab's data plane implementation.

## Catalog choice

Nessie `0.110.1` uses the **JDBC2** version store backed by PostgreSQL. The Iceberg REST
endpoint is `http://127.0.0.1:19120/iceberg`. Nessie is configured with:

- default warehouse `warehouse` at `s3://warehouse/`;
- S3 endpoint `http://127.0.0.1:8333`, region `us-east-1`, path-style access;
- `AUTH_TYPE=APPLICATION_GLOBAL` with local credentials in Nessie's environment so it can write
  snapshot metadata to SeaweedFS.

Nessie auth/authz is disabled for the lab. Do not expose it outside the host.

## Query and transform

- Trino `484` uses `iceberg.catalog.type=rest` against Nessie.
- The catalog properties are rendered from a template into `.runtime/trino/catalog/` at `make up`,
  so no credentials are committed.
- dbt-trino connects with `method: none` and the `iceberg` catalog.
- Staging models read raw Iceberg tables via `sources.yml`.
- Mart models materialize as Iceberg tables in the `analytics` schema.
- A singular test `assert_raw_orders_unique` fails if a duplicate `order_id` is inserted into
  `raw.raw_orders`. This is the quality gate exercised by `test_quality_gate.py`.

## Synthetic data

`generate_data.py` generates 5 customers and 10 orders. It:

1. writes Parquet files to `s3://raw/` with `s3fs`;
2. reads them back from S3;
3. adds Parquet field IDs;
4. creates Iceberg tables via PyIceberg REST and appends the data.

Re-running the seed drops and recreates the raw Iceberg tables, so the lab is reproducible.
