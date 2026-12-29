"""Runs each control-total query on a tiny dataset whose answers can be checked by hand."""

from collections.abc import Iterator

import duckdb
import pytest

from export.gold import CONTROL_TOTALS_DIR, read_control_total
from tests.fake_databricks import FakeConnection
from tests.sample_gold import SAMPLE_GOLD


@pytest.fixture
def conn() -> Iterator[FakeConnection]:
    with duckdb.connect() as db:
        db.execute(SAMPLE_GOLD)
        yield FakeConnection(db)


def check(conn: FakeConnection, name: str, expected: dict[str, dict[str, float]]) -> None:
    """Run one query and compare every group with the expected values."""
    result = read_control_total(conn, CONTROL_TOTALS_DIR / f"{name}.sql")
    # Pytest shows this when a test fails, or always with the -s option.
    print(f"\n{name}")
    for group, values in result.items():
        print(f"  {group}: {values}")
    assert set(result) == set(expected)
    for group, values in expected.items():
        assert result[group] == pytest.approx(values), f"wrong values for {group}"


def test_net_revenue(conn: FakeConnection) -> None:
    expected = {
        "2024": {"net_revenue_gbp": 100},
        "2025": {"net_revenue_gbp": 440},
        "total": {"net_revenue_gbp": 540},
    }
    check(conn, "net_revenue", expected)


def test_active_customers(conn: FakeConnection) -> None:
    expected = {
        "2024": {"active_customers": 1},
        "2025": {"active_customers": 2},
        "total": {"active_customers": 2},
    }
    check(conn, "active_customers", expected)


def test_average_order_value(conn: FakeConnection) -> None:
    expected = {
        "2024": {"average_order_value_gbp": 100},
        "2025": {"average_order_value_gbp": 220},
        "total": {"average_order_value_gbp": 180},
    }
    check(conn, "average_order_value", expected)


def test_sales_by_year(conn: FakeConnection) -> None:
    expected = {
        "2024": {
            "net_revenue_usd": 200,
            "gross_profit_gbp": 52,
            "gross_profit_usd": 104,
            "gross_margin": 0.52,
            "total_orders": 1,
            "average_order_value_usd": 200,
            "units_sold": 10,
            "return_rate": 0,
        },
        "2025": {
            "net_revenue_usd": 550,
            "gross_profit_gbp": 110,
            "gross_profit_usd": 137.5,
            "gross_margin": 0.25,
            "total_orders": 2,
            "average_order_value_usd": 275,
            "units_sold": 44,
            "return_rate": 0.12,
        },
        "total": {
            "net_revenue_usd": 750,
            "gross_profit_gbp": 162,
            "gross_profit_usd": 241.5,
            "gross_margin": 0.3,
            "total_orders": 3,
            "average_order_value_usd": 250,
            "units_sold": 54,
            "return_rate": 0.1,
        },
    }
    check(conn, "sales_by_year", expected)


def test_sales_by_category(conn: FakeConnection) -> None:
    expected = {
        "Candles": {
            "net_revenue_gbp": 260,
            "gross_profit_gbp": 80,
            "gross_margin": 80 / 260,
            "units_sold": 26,
            "return_rate": 0,
        },
        "Mugs": {
            "net_revenue_gbp": 280,
            "gross_profit_gbp": 82,
            "gross_margin": 82 / 280,
            "units_sold": 28,
            "return_rate": 60 / 340,
        },
        "total": {
            "net_revenue_gbp": 540,
            "gross_profit_gbp": 162,
            "gross_margin": 0.3,
            "units_sold": 54,
            "return_rate": 0.1,
        },
    }
    check(conn, "sales_by_category", expected)


def test_customers_by_segment(conn: FakeConnection) -> None:
    # C1 bought in both segments, so the segments add up to more than the total.
    expected = {
        "Retail": {"total_orders": 2, "average_order_value_gbp": 170, "active_customers": 2},
        "Wholesale": {"total_orders": 1, "average_order_value_gbp": 200, "active_customers": 1},
        "total": {"total_orders": 3, "average_order_value_gbp": 180, "active_customers": 2},
    }
    check(conn, "customers_by_segment", expected)


def test_receivables_by_year(conn: FakeConnection) -> None:
    expected = {
        "2024": {
            "accounts_receivable_gbp": 30,
            "accounts_receivable_usd": 60,
            "overdue_share": 1,
        },
        "2025": {
            "accounts_receivable_gbp": 110,
            "accounts_receivable_usd": 137.5,
            "overdue_share": 0.75,
        },
        "total": {
            "accounts_receivable_gbp": 140,
            "accounts_receivable_usd": 197.5,
            "overdue_share": 0.8,
        },
    }
    check(conn, "receivables_by_year", expected)


def test_receivables_by_segment(conn: FakeConnection) -> None:
    expected = {
        "Retail": {"accounts_receivable_gbp": 50, "overdue_share": 0.5},
        "Wholesale": {"accounts_receivable_gbp": 90, "overdue_share": 1},
        "total": {"accounts_receivable_gbp": 140, "overdue_share": 0.8},
    }
    check(conn, "receivables_by_segment", expected)


def test_stock_by_year(conn: FakeConnection) -> None:
    # Stock at the end of each year, so 2025 includes what was left from 2024.
    expected = {
        "2024": {"stock_on_hand": 150, "stock_value_gbp": 600, "stock_value_usd": 1200},
        "2025": {"stock_on_hand": 140, "stock_value_gbp": 520, "stock_value_usd": 1100},
        "total": {"stock_on_hand": 140, "stock_value_gbp": 520, "stock_value_usd": 1100},
    }
    check(conn, "stock_by_year", expected)


def test_stock_by_category(conn: FakeConnection) -> None:
    expected = {
        "Candles": {"stock_on_hand": 80, "stock_value_gbp": 400},
        "Mugs": {"stock_on_hand": 60, "stock_value_gbp": 120},
        "total": {"stock_on_hand": 140, "stock_value_gbp": 520},
    }
    check(conn, "stock_by_category", expected)


@pytest.mark.parametrize(
    ("name", "table", "column"),
    [
        ("net_revenue", "fact_sales", "date_key"),
        ("average_order_value", "fact_sales", "date_key"),
        ("active_customers", "fact_sales", "date_key"),
        ("sales_by_year", "fact_sales", "date_key"),
        ("sales_by_category", "fact_sales", "product_key"),
        ("customers_by_segment", "fact_sales", "customer_key"),
        ("receivables_by_year", "fact_receivables", "due_date_key"),
        ("receivables_by_segment", "fact_receivables", "customer_key"),
        ("stock_by_year", "fact_stock_movements", "date_key"),
        ("stock_by_category", "fact_stock_movements", "product_key"),
    ],
)
def test_stops_when_a_row_has_no_match(
    conn: FakeConnection, name: str, table: str, column: str
) -> None:
    # One row without a date, customer or product must stop the export, not vanish from it.
    conn.db.execute(f"update gold.{table} set {column} = null where rowid = 0")
    with pytest.raises(ValueError, match="more than one 'total' row"):
        read_control_total(conn, CONTROL_TOTALS_DIR / f"{name}.sql")
