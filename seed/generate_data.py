#!/usr/bin/env python3
"""Generate synthetic raw data in S3/SeaweedFS and load it into Iceberg via Nessie."""

from __future__ import annotations

import io
import os
from datetime import date
from decimal import Decimal

import pyarrow as pa
import pyarrow.parquet as pq
from pyiceberg.catalog import load_catalog
from pyiceberg.exceptions import NoSuchTableError
from pyiceberg.io.pyarrow import pyarrow_to_schema
from s3fs import S3FileSystem

S3_ENDPOINT = os.environ.get("S3_ENDPOINT_URL", "http://seaweedfs:8333")
S3_ACCESS_KEY = os.environ.get("S3_ACCESS_KEY", "admin")
S3_SECRET_KEY = os.environ.get("S3_SECRET_KEY", "secret")
NESSIE_URI = os.environ.get("NESSIE_URI", "http://nessie:19120/iceberg")
WAREHOUSE = os.environ.get("WAREHOUSE", "s3://warehouse/")
REGION = "us-east-1"


def with_field_ids(table: pa.Table) -> pa.Table:
    fields = []
    for position, field in enumerate(table.schema, start=1):
        metadata = dict(field.metadata or {})
        metadata[b"PARQUET:field_id"] = str(position).encode()
        fields.append(field.with_metadata(metadata))
    return table.cast(pa.schema(fields))


def s3_filesystem() -> S3FileSystem:
    return S3FileSystem(
        key=S3_ACCESS_KEY,
        secret=S3_SECRET_KEY,
        client_kwargs={"endpoint_url": S3_ENDPOINT, "region_name": REGION},
    )


def ensure_buckets(fs: S3FileSystem, buckets: list[str]) -> None:
    for bucket in buckets:
        try:
            fs.mkdir(bucket)
        except FileExistsError:
            pass


def build_tables() -> dict[str, pa.Table]:
    customers = pa.table(
        {
            "customer_id": pa.array(
                ["c001", "c002", "c003", "c004", "c005"], type=pa.string()
            ),
            "name": pa.array(
                ["Ana", "Bruno", "Carla", "Diego", "Elisa"], type=pa.string()
            ),
            "email": pa.array(
                [
                    "ana@example.com",
                    "bruno@example.com",
                    "carla@example.com",
                    "diego@example.com",
                    "elisa@example.com",
                ],
                type=pa.string(),
            ),
            "created_at": pa.array(
                [
                    date(2025, 1, 1),
                    date(2025, 1, 2),
                    date(2025, 1, 3),
                    date(2025, 1, 4),
                    date(2025, 1, 5),
                ],
                type=pa.date32(),
            ),
        }
    )

    orders = pa.table(
        {
            "row_id": pa.array([f"r{i:04d}" for i in range(1, 11)], type=pa.string()),
            "order_id": pa.array(
                [f"o{i:04d}" for i in range(1, 11)], type=pa.string()
            ),
            "customer_id": pa.array(
                ["c001", "c002", "c003", "c004", "c005", "c001", "c002", "c003", "c004", "c005"],
                type=pa.string(),
            ),
            "order_date": pa.array(
                [
                    date(2025, 1, 5),
                    date(2025, 1, 6),
                    date(2025, 1, 7),
                    date(2025, 1, 8),
                    date(2025, 1, 9),
                    date(2025, 1, 10),
                    date(2025, 1, 11),
                    date(2025, 1, 12),
                    date(2025, 1, 13),
                    date(2025, 1, 14),
                ],
                type=pa.date32(),
            ),
            "amount": pa.array(
                [
                    Decimal("120.50"),
                    Decimal("89.90"),
                    Decimal("250.00"),
                    Decimal("45.75"),
                    Decimal("310.20"),
                    Decimal("15.00"),
                    Decimal("99.99"),
                    Decimal("180.00"),
                    Decimal("60.40"),
                    Decimal("420.10"),
                ],
                type=pa.decimal128(10, 2),
            ),
            "status": pa.array(
                ["completed", "pending", "completed", "cancelled", "completed", "pending", "completed", "pending", "completed", "completed"],
                type=pa.string(),
            ),
        }
    )
    return {"raw_customers": customers, "raw_orders": orders}


def upload_raw(fs: S3FileSystem, tables: dict[str, pa.Table]) -> None:
    ensure_buckets(fs, ["raw", "staging", "curated", "warehouse"])
    for name, table in tables.items():
        with fs.open(f"raw/{name}.parquet", "wb") as handle:
            pq.write_table(table, handle)
        print(f"raw parquet uploaded: s3://raw/{name}.parquet")


def read_raw(fs: S3FileSystem, name: str) -> pa.Table:
    with fs.open(f"raw/{name}.parquet", "rb") as handle:
        return pq.read_table(handle)


def load_iceberg(fs: S3FileSystem) -> None:
    catalog = load_catalog(
        "nessie",
        **{
            "type": "rest",
            "uri": NESSIE_URI,
            "warehouse": WAREHOUSE,
            "s3.endpoint": S3_ENDPOINT,
            "s3.access-key-id": S3_ACCESS_KEY,
            "s3.secret-access-key": S3_SECRET_KEY,
            "s3.region": REGION,
        },
    )
    catalog.create_namespace_if_not_exists("raw")

    for name in ("raw_customers", "raw_orders"):
        table_data = read_raw(fs, name)
        identifier = f"raw.{name}"
        try:
            catalog.drop_table(identifier)
        except NoSuchTableError:
            pass
        iceberg_table = catalog.create_table(
            identifier, schema=pyarrow_to_schema(with_field_ids(table_data).schema)
        )
        iceberg_table.append(table_data)
        print(f"iceberg table loaded: {identifier}")


def main() -> None:
    fs = s3_filesystem()
    tables = build_tables()
    upload_raw(fs, tables)
    load_iceberg(fs)


if __name__ == "__main__":
    main()
