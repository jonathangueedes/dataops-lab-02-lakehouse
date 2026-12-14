from __future__ import annotations

import os
import subprocess
from pathlib import Path

import pytest
import trino

ROOT = Path(__file__).resolve().parents[1]


def trino_connection(schema: str = "raw"):
    return trino.dbapi.connect(
        host=os.environ.get("TRINO_HOST", "127.0.0.1"),
        port=int(os.environ.get("TRINO_PORT", "8080")),
        user=os.environ.get("TRINO_USER", "trino"),
        catalog=os.environ.get("TRINO_CATALOG", "iceberg"),
        schema=schema,
    )


@pytest.fixture(scope="session")
def trino_raw():
    return trino_connection("raw")


@pytest.fixture(scope="session")
def trino_analytics():
    return trino_connection("analytics")


def run_dbt(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["docker", "compose", "--profile", "tools", "run", "--rm", "dbt", *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
