from __future__ import annotations


def query_one(connection, sql: str):
    cursor = connection.cursor()
    cursor.execute(sql)
    return cursor.fetchone()


def test_trino_is_up(trino_raw):
    assert query_one(trino_raw, "SELECT 1")[0] == 1


def test_raw_iceberg_tables(trino_raw):
    assert query_one(trino_raw, "SELECT count(*) FROM raw.raw_customers")[0] == 5
    assert query_one(trino_raw, "SELECT count(*) FROM raw.raw_orders")[0] == 10


def test_marts(trino_analytics):
    assert query_one(trino_analytics, "SELECT count(*) FROM analytics.fct_orders")[0] == 10
    assert query_one(trino_analytics, "SELECT count(*) FROM analytics.dim_customers")[0] == 5
    assert query_one(trino_analytics, "SELECT count(*) FROM analytics.mart_daily_revenue")[0] == 6
