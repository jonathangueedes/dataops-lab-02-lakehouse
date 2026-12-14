# AGENTS.md

This repository is the implementation shell for **DataOps Lab 02 — Lakehouse**.

Before changing anything, read the umbrella context:

1. <https://github.com/jonathangueedes/dataops/blob/main/AGENTS.md>
2. <https://github.com/jonathangueedes/dataops/blob/main/docs/handoff.md>
3. <https://github.com/jonathangueedes/dataops/blob/main/docs/architecture.md>
4. <https://github.com/jonathangueedes/dataops/blob/main/docs/decisions/0003-control-data-plane.md>

5. `SPEC.md` (implementation specification for this lab)

## Local scope

Build a local lakehouse with MinIO, Iceberg, Trino, and dbt, including tests, documentation, and lineage.

In scope: MinIO buckets, Iceberg catalog, Trino catalog, dbt-trino, dbt-duckdb for fast iteration, dbt tests and docs.

## Current state

Shell only. No implementation. `make up` is a placeholder. The README contains the lab architecture in Mermaid.

## Rules

- No real AWS resources or credentials.
- Pin image tags, Trino/Iceberg versions, dbt versions, and Python dependencies.
- Keep the data plane in MinIO/Trino/Iceberg; do not move it into the AWS Emulator.
- `dbt-trino` is the primary adapter. `dbt-athena` is an optional compatibility experiment.
- Update the README Mermaid diagram if the implementation changes the architecture.
- Update the umbrella handoff when the lab state changes.

## Next task

1. Add MinIO and PostgreSQL manifests.
2. Add an Iceberg REST catalog and Trino catalog.
3. Add a seed dataset in Parquet.
4. Create the dbt project with staging and marts.
5. Add dbt tests and docs.
6. Add a teardown/rebuild verification.
