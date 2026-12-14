# AGENTS.md

This repository is the implementation of **DataOps Lab 02 — Lakehouse**.

Before changing anything, read the umbrella context:

1. <https://github.com/jonathangueedes/dataops/blob/main/AGENTS.md>
2. <https://github.com/jonathangueedes/dataops/blob/main/docs/handoff.md>
3. <https://github.com/jonathangueedes/dataops/blob/main/docs/architecture.md>
4. `SPEC.md`
5. `docs/design.md` and `docs/versions.md`

## Local scope

Build and validate a lakehouse with SeaweedFS (S3), Nessie + PostgreSQL (Iceberg REST),
Trino, dbt-trino, and quality gates.

## Current state

Implemented. `make up`, `make seed`, `make dbt-build`, and `make test` pass.
The stack uses host networking because the workstation's firewalld blocks custom Docker bridges.

## Rules

- No real AWS credentials or customer data.
- Pin image digests and Python package versions.
- Keep S3 credentials in env/config templates, never in committed files.
- PyArrow tables must carry `PARQUET:field_id` metadata before Iceberg schema conversion.
- `dbt-trino` is the primary adapter; `dbt-athena` is not used here.
- A duplicate `order_id` must fail the singular quality gate.
- Update the README Mermaid diagram and umbrella handoff when the architecture changes.

## Commands

```bash
make up
make seed
make dbt-build
make test
make down
make lint
```

## Known constraints

- SeaweedFS replaces MinIO (official images/binaries unavailable).
- Nessie auth/authz is disabled and uses JDBC2 with PostgreSQL.
- The host networking mode is a local firewalld workaround.
- Nessie needs AWS credentials in its environment to write snapshot metadata.
