"""Copies the gold tables from Databricks into Parquet files, with a manifest to check them by.

Run it from the project folder with:
    uv run --env-file .env python -m export.gold
"""

import json
import os
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

import pyarrow.parquet as pq
from databricks import sql
from databricks.sql.client import Connection

PROJECT_DIR = Path(__file__).resolve().parents[1]
CONTROL_TOTALS_DIR = PROJECT_DIR / "export" / "control_totals"
SNAPSHOT_DIR = PROJECT_DIR / "data" / "snapshot"

GOLD_TABLES = (
    "dim_customer",
    "dim_date",
    "dim_product",
    "dim_product_abc",
    "dim_supplier",
    "fact_purchases",
    "fact_receivables",
    "fact_sales",
    "fact_stock_movements",
)

# Only the pipeline needs this column, and not every table has it.
PIPELINE_COLUMN = "_ingested_at"


def get_databricks_config() -> dict[str, str]:
    """Read the connection settings, and name every one that is missing."""
    host = os.getenv("DATABRICKS_HOST", "").strip()
    settings = {
        "DATABRICKS_HOST": host.removeprefix("https://").rstrip("/"),
        "DATABRICKS_HTTP_PATH": os.getenv("DATABRICKS_HTTP_PATH", "").strip(),
        "DATABRICKS_TOKEN": os.getenv("DATABRICKS_TOKEN", "").strip(),
    }
    missing = [name for name, value in settings.items() if not value]
    if missing:
        raise ValueError(f"Missing Databricks settings: {', '.join(missing)}")
    return {
        "server_hostname": settings["DATABRICKS_HOST"],
        "http_path": settings["DATABRICKS_HTTP_PATH"],
        "access_token": settings["DATABRICKS_TOKEN"],
        "catalog": os.getenv("DATABRICKS_CATALOG", "").strip() or "erp_analytics",
    }


@contextmanager
def get_connection() -> Iterator[Connection]:
    """Open a Databricks connection and always close it afterwards."""
    conn = sql.connect(**get_databricks_config())
    try:
        yield conn
    finally:
        conn.close()


def export_table(conn: Connection, table: str, out_dir: Path) -> int:
    """Copy one gold table to a Parquet file and return its row count."""
    with conn.cursor() as cursor:
        cursor.execute(f"select * from gold.{table}")
        data = cursor.fetchall_arrow()
    if data.num_rows == 0:
        raise ValueError(f"gold.{table} is empty")
    if PIPELINE_COLUMN in data.column_names:
        data = data.drop_columns(PIPELINE_COLUMN)
    pq.write_table(data, out_dir / f"{table}.parquet")
    return data.num_rows


def read_last_sale_date(conn: Connection) -> date:
    """Return the date of the last sale, which the app treats as today."""
    with conn.cursor() as cursor:
        cursor.execute("select max(date_key) from gold.fact_sales")
        [(date_key,)] = cursor.fetchall()
    return datetime.strptime(str(date_key), "%Y%m%d").date()


def read_control_total(conn: Connection, sql_file: Path) -> dict[str, dict[str, Any]]:
    """Run one control-total query and return its metrics for each group, plus the total.

    The first column is the group, such as a year. Every other column is a metric.
    """
    with conn.cursor() as cursor:
        cursor.execute(sql_file.read_text(encoding="utf-8"))
        metrics = [column[0] for column in cursor.description][1:]
        rows = cursor.fetchall()
    totals: dict[str, dict[str, Any]] = {}
    for group, *values in rows:
        key = "total" if group is None else str(group)
        if key in totals:
            # Rows without a group look just like the total, so one would replace the other.
            raise ValueError(
                f"{sql_file.name} returned more than one '{key}' row. "
                "Some rows probably have no matching date, customer or product."
            )
        numbers = [float(value) if isinstance(value, Decimal) else value for value in values]
        totals[key] = dict(zip(metrics, numbers, strict=True))
    return totals


def export_gold(conn: Connection, out_dir: Path, exported_on: date) -> None:
    """Export every gold table, then write the manifest."""
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = out_dir / "manifest.json"
    # The manifest is removed first and written last, so having one means the export finished.
    manifest_path.unlink(missing_ok=True)

    tables = {}
    for table in GOLD_TABLES:
        rows = export_table(conn, table, out_dir)
        tables[table] = {"rows": rows}
        print(f"{table}: {rows:,} rows")

    control_totals = {
        sql_file.stem: read_control_total(conn, sql_file)
        for sql_file in sorted(CONTROL_TOTALS_DIR.glob("*.sql"))
    }

    manifest = {
        "exported_on": exported_on.isoformat(),
        "data_through": read_last_sale_date(conn).isoformat(),
        "tables": tables,
        "control_totals": control_totals,
    }
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Snapshot saved in {out_dir}")


if __name__ == "__main__":
    with get_connection() as connection:
        export_gold(connection, SNAPSHOT_DIR, date.today())
