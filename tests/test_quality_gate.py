from __future__ import annotations

import uuid

from conftest import run_dbt


def fetchone(connection, sql: str):
    cursor = connection.cursor()
    cursor.execute(sql)
    return cursor.fetchone()


def execute(connection, sql: str) -> None:
    connection.cursor().execute(sql)


def test_duplicate_order_is_caught(trino_raw):
    order_id, customer_id, order_date, amount, status = fetchone(
        trino_raw,
        "SELECT order_id, customer_id, CAST(order_date AS VARCHAR), "
        "CAST(amount AS VARCHAR), status FROM raw.raw_orders LIMIT 1",
    )
    row_id = f"dup-{uuid.uuid4().hex[:8]}"

    insert = (
        "INSERT INTO raw.raw_orders "
        "(row_id, order_id, customer_id, order_date, amount, status) "
        f"VALUES ('{row_id}', '{order_id}', '{customer_id}', DATE '{order_date}', "
        f"CAST('{amount}' AS DECIMAL(10,2)), '{status}')"
    )

    try:
        execute(trino_raw, insert)
        failed = run_dbt("test", "--select", "assert_raw_orders_unique")
        assert failed.returncode != 0, "duplicate order_id should fail the singular test"
    finally:
        execute(trino_raw, f"DELETE FROM raw.raw_orders WHERE row_id = '{row_id}'")

    passed = run_dbt("test", "--select", "assert_raw_orders_unique")
    assert passed.returncode == 0, passed.stdout + passed.stderr
