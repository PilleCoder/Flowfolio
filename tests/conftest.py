"""Pytest fixtures and shared test setup.

This centralizes common test plumbing used across the test suite:
- ensure the project root is on `sys.path` so tests can import package modules
- provide fixtures for repo root, temporary processed directory, and sample raw data
"""
from __future__ import annotations

from pathlib import Path
import os
import sys

import pytest


# Ensure repo root is on sys.path for all tests
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


@pytest.fixture(scope="session")
def repo_root() -> str:
    """Return the repository root directory as a string."""
    return str(ROOT)


@pytest.fixture
def tmp_processed_dir(tmp_path: Path) -> str:
    """Create and return a temporary `processed` directory path for tests."""
    p = tmp_path / "processed"
    p.mkdir()
    return str(p)


@pytest.fixture
def sample_raw_dir(repo_root: str) -> str:
    """Return the path to `data/raw` inside the repository (may not exist in some test contexts)."""
    return os.path.join(repo_root, "data", "raw")


@pytest.fixture
def sample_miles_csv_path(sample_raw_dir: str) -> str | None:
    """Return the first CSV path under `data/raw/miles_and_more` if present, otherwise None."""
    p = Path(sample_raw_dir) / "miles_and_more"
    if not p.exists():
        return None
    files = sorted([f for f in p.iterdir() if f.suffix.lower() == ".csv"])
    return str(files[0]) if files else None
