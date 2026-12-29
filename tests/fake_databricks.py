"""DuckDB dressed up as a Databricks connection, so tests need no password."""

from types import TracebackType
from typing import Any, Self

import duckdb
import pyarrow as pa


class FakeCursor:
    """The few Databricks cursor features the export uses, answered by DuckDB."""

    def __init__(self, db: duckdb.DuckDBPyConnection) -> None:
        self._cursor = db.cursor()

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self._cursor.close()

    @property
    def description(self) -> list[tuple[Any, ...]]:
        return self._result.description

    def execute(self, query: str) -> None:
        self._result = self._cursor.sql(query)

    def fetchall(self) -> list[tuple[Any, ...]]:
        return self._result.fetchall()

    def fetchall_arrow(self) -> pa.Table:
        return self._result.to_arrow_table()


class FakeConnection:
    def __init__(self, db: duckdb.DuckDBPyConnection) -> None:
        self.db = db

    def cursor(self) -> FakeCursor:
        return FakeCursor(self.db)
