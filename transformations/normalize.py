"""Normalization utilities for transaction DataFrames.

Provide small, well-documented helpers to clean and normalize imported
transaction data to the canonical schema (`schema.STANDARD_COLUMNS`).

Functions:
- normalize_transactions(df): ensure columns present, parse types, strip strings,
  sort by date and remove duplicates.
"""
from __future__ import annotations

from typing import Iterable, List, Optional

import pandas as pd

from schema import STANDARD_COLUMNS


def _ensure_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Ensure all STANDARD_COLUMNS exist on DataFrame (add missing with None/empty)."""
    out = df.copy()
    for col in STANDARD_COLUMNS:
        if col not in out.columns:
            out[col] = None
    return out


def _parse_types(df: pd.DataFrame) -> pd.DataFrame:
    """Convert types: parse dates and ensure amount numeric.

    This function is intentionally conservative: it won't raise on parse errors.
    """
    out = df.copy()
    if "date" in out.columns:
        out["date"] = pd.to_datetime(out["date"], dayfirst=True, errors="coerce")
    if "amount" in out.columns:
        out["amount"] = pd.to_numeric(out["amount"], errors="coerce")
    return out


def normalize_transactions(df: pd.DataFrame, drop_exact_duplicates: bool = True, sort_by: Iterable[str] | None = None) -> pd.DataFrame:
    """Normalize a transaction DataFrame to the canonical schema.

    Steps performed:
    - Ensure all `STANDARD_COLUMNS` exist (missing columns get None or empty strings)
    - Strip whitespace from string columns
    - Parse `date` to datetime and `amount` to numeric
    - Optionally drop exact duplicates and sort

    Returns a cleaned DataFrame with columns ordered as `STANDARD_COLUMNS`.
    """
    if df is None or df.empty:
        return pd.DataFrame(columns=STANDARD_COLUMNS)

    out = _ensure_columns(df)

    # Strip whitespace for object/string columns
    for col in out.select_dtypes(include=["object"]).columns:
        out[col] = out[col].astype(str).str.strip()

    out = _parse_types(out)

    # Sorting
    if sort_by is None:
        # default ordering: date, account_name, amount
        sort_by = ["date", "account_name", "amount"]

    # Only keep columns that exist in out
    sort_cols = [c for c in sort_by if c in out.columns]
    if sort_cols:
        out = out.sort_values(sort_cols, na_position="last").reset_index(drop=True)

    if drop_exact_duplicates:
        out = out.drop_duplicates().reset_index(drop=True)

    # Reorder columns to STANDARD_COLUMNS
    out = out[[c for c in STANDARD_COLUMNS if c in out.columns]]
    return out


__all__ = ["normalize_transactions"]
