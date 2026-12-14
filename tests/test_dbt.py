from __future__ import annotations

from conftest import run_dbt


def test_dbt_tests_pass():
    result = run_dbt("test")
    assert result.returncode == 0, result.stdout + result.stderr


def test_dbt_docs_generated():
    result = run_dbt("docs", "generate")
    assert result.returncode == 0, result.stdout + result.stderr
    assert (result.stdout or "").strip() != ""
