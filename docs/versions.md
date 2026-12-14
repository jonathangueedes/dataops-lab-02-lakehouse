# Versions

Pinned on 2026-12-14.

| Component | Version / digest |
|---|---|
| S3 store | `chrislusf/seaweedfs@sha256:ac75168c58bd25cb9a01ae7e41647373c53a20894ed5696f3aa2d17f12a29e6f` |
| PostgreSQL | `postgres@sha256:69bacad2d537e24ac7f3e54cf875c3f0c2e8a985a40db3f63d27ab777748cd67` (`17.12-alpine`) |
| Nessie | `ghcr.io/projectnessie/nessie@sha256:d433f04a50bcee244196d6e815329ceacac4db9da09988f539977778cf9780b1` (`0.110.1`) |
| Trino | `trinodb/trino@sha256:0d22d9d4333a49dbb3194118d9a14e6726ed90f7eb76afdfe883df90a8b6ece1` (`484`) |
| Tool images base | `python@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016` (`3.12-slim`) |
| PyIceberg | `0.12.0` with `s3fs` and `pyarrow` extras |
| PyArrow | `26.0.1` |
| dbt-trino | `1.12.0` |
| dbt-core | `1.12.8` |
| Trino Python client | `0.341.0` |
| pytest | `9.2.0` |

## Environment constraints

- The workstation's firewalld blocks Docker user-defined bridges for container-to-container traffic.
  The Compose stack therefore uses `network_mode: host` and `localhost` endpoints. This is a
  local-only lab constraint; on a workstation without that restriction, service names can be used.
- MinIO official images and binaries are no longer distributed (Docker/Quay 404, dl.min.io 410).
  SeaweedFS is used as the S3-compatible data plane. See `docs/design.md`.
- Nessie auth/authz is disabled and uses JDBC2 with PostgreSQL. Do not expose it outside localhost.
- PyArrow tables must carry `PARQUET:field_id` metadata for `pyarrow_to_schema`.
