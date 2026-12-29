"""Tests the export with DuckDB standing in for Databricks, so no password is needed."""

import json
from collections.abc import Iterator
from datetime import date
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from export import gold
from tests.fake_databricks import FakeConnection
from tests.sample_gold import SAMPLE_GOLD

EXPORTED_ON = date(2026, 12, 30)

TABLES = {
    "dim_customer",
    "dim_date",
    "dim_product",
    "dim_product_abc",
    "dim_supplier",
    "fact_purchases",
    "fact_receivables",
    "fact_sales",
    "fact_stock_movements",
}

# The tables the control totals don't use only need to exist and have a row.
OTHER_TABLES = """
create table gold.dim_product_abc as select 1 as product_key;
create table gold.dim_supplier as select 1 as supplier_key, now() as _ingested_at;
create table gold.fact_purchases as select 1 as invoice_id, now() as _ingested_at;
"""


@pytest.fixture
def conn() -> Iterator[FakeConnection]:
    with duckdb.connect() as db:
        db.execute(SAMPLE_GOLD + OTHER_TABLES)
        yield FakeConnection(db)


def read_manifest(folder: Path) -> dict[str, Any]:
    return json.loads((folder / "manifest.json").read_text(encoding="utf-8"))


def test_writes_one_parquet_file_per_gold_table(conn: FakeConnection, tmp_path: Path) -> None:
    gold.export_gold(conn, tmp_path, EXPORTED_ON)
    assert {file.stem for file in tmp_path.glob("*.parquet")} == TABLES


def test_leaves_out_the_pipeline_column(conn: FakeConnection, tmp_path: Path) -> None:
    gold.export_gold(conn, tmp_path, EXPORTED_ON)
    assert pq.read_schema(tmp_path / "dim_supplier.parquet").names == ["supplier_key"]


def test_keeps_money_exact(conn: FakeConnection, tmp_path: Path) -> None:
    gold.export_gold(conn, tmp_path, EXPORTED_ON)
    schema = pq.read_schema(tmp_path / "fact_sales.parquet")
    assert schema.field("net_amount_gbp").type == pa.decimal128(18, 2)


def test_manifest_records_the_export_date(conn: FakeConnection, tmp_path: Path) -> None:
    gold.export_gold(conn, tmp_path, EXPORTED_ON)
    assert read_manifest(tmp_path)["exported_on"] == "2026-12-30"


def test_manifest_records_the_last_sale_date(conn: FakeConnection, tmp_path: Path) -> None:
    gold.export_gold(conn, tmp_path, EXPORTED_ON)
    assert read_manifest(tmp_path)["data_through"] == "2025-06-20"


def test_manifest_records_row_counts(conn: FakeConnection, tmp_path: Path) -> None:
    gold.export_gold(conn, tmp_path, EXPORTED_ON)
    tables = read_manifest(tmp_path)["tables"]
    assert set(tables) == TABLES
    assert tables["fact_sales"] == {"rows": 5}


def test_manifest_records_control_totals(conn: FakeConnection, tmp_path: Path) -> None:
    gold.export_gold(conn, tmp_path, EXPORTED_ON)
    totals = read_manifest(tmp_path)["control_totals"]
    assert set(totals) == {file.stem for file in gold.CONTROL_TOTALS_DIR.glob("*.sql")}
    assert totals["net_revenue"] == {
        "2024": {"net_revenue_gbp": 100},
        "2025": {"net_revenue_gbp": 440},
        "total": {"net_revenue_gbp": 540},
    }


def test_failed_export_leaves_no_manifest(conn: FakeConnection, tmp_path: Path) -> None:
    gold.export_gold(conn, tmp_path, EXPORTED_ON)
    conn.db.execute("drop table gold.fact_stock_movements")
    with pytest.raises(duckdb.CatalogException):
        gold.export_gold(conn, tmp_path, EXPORTED_ON)
    assert not (tmp_path / "manifest.json").exists()


def test_stops_on_an_empty_table(conn: FakeConnection, tmp_path: Path) -> None:
    conn.db.execute("delete from gold.dim_supplier")
    with pytest.raises(ValueError, match="gold.dim_supplier is empty"):
        gold.export_gold(conn, tmp_path, EXPORTED_ON)


def test_config_names_every_missing_setting(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABRICKS_HOST", "example.com")
    monkeypatch.delenv("DATABRICKS_HTTP_PATH", raising=False)
    monkeypatch.setenv("DATABRICKS_TOKEN", " ")
    with pytest.raises(ValueError, match="DATABRICKS_HTTP_PATH, DATABRICKS_TOKEN"):
        gold.get_databricks_config()


def test_connection_uses_the_settings_and_closes(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABRICKS_HOST", "https://example.com/")
    monkeypatch.setenv("DATABRICKS_HTTP_PATH", "/sql/1.0/warehouses/abc")
    monkeypatch.setenv("DATABRICKS_TOKEN", "fake-token")
    monkeypatch.delenv("DATABRICKS_CATALOG", raising=False)
    connect = MagicMock()
    monkeypatch.setattr(gold.sql, "connect", connect)

    with gold.get_connection() as conn:
        assert conn is connect.return_value
        conn.close.assert_not_called()

    connect.assert_called_once_with(
        server_hostname="example.com",
        http_path="/sql/1.0/warehouses/abc",
        access_token="fake-token",
        catalog="erp_analytics",
    )
    conn.close.assert_called_once_with()
