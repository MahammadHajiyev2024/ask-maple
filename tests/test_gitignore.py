"""Checks that git ignores secrets and data files, so they can't be committed by accident."""

import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]


def is_ignored(path: str) -> bool:
    """Ask git whether .gitignore covers a path. The file doesn't need to exist."""
    result = subprocess.run(
        ["git", "check-ignore", "--quiet", "--no-index", path],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    # Git answers 0 for ignored and 1 for not ignored. Anything else is an error.
    if result.returncode not in (0, 1):
        raise RuntimeError(result.stderr)
    return result.returncode == 0


@pytest.mark.parametrize(
    "path",
    [
        ".env",
        ".env.local",
        "data/fact_sales.parquet",
        "data/manifest.json",
        "fact_sales.parquet",
        "ask_maple.duckdb",
        "ask_maple.duckdb.wal",
    ],
)
def test_secrets_and_data_are_ignored(path: str) -> None:
    assert is_ignored(path)


@pytest.mark.parametrize("path", [".env.example", "tests/fixtures/fact_sales.parquet"])
def test_example_settings_and_test_samples_are_kept(path: str) -> None:
    assert not is_ignored(path)
