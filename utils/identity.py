"""Helpers to compute a canonical identity key for transactions.

The canonical identity (tx_id) is a deterministic hash computed from a set of
columns (by default: date, amount, description, account_name, source). This
helps reliably detect duplicates across imports even when row ordering or
non-identity columns differ.
"""
from __future__ import annotations

import hashlib
from typing import Iterable, List, Optional

import pandas as pd


def compute_tx_id(df: pd.DataFrame, columns: Optional[Iterable[str]] = None, key_name: str = "tx_id") -> pd.Series:
    """Return a pandas Series with a deterministic hex hash per row.

    - `columns`: iterable of column names used to build the identity string.
      Defaults to ('date','amount','description','account_name','source').
    - The function will treat missing columns as empty strings.
    """
    if df is None or df.empty:
        return pd.Series(dtype=object)

    cols: List[str] = list(columns) if columns is not None else ["date", "amount", "description", "account_name", "source"]

    # Ensure columns exist and produce string values
    s = df.copy()
    for c in cols:
        if c not in s.columns:
            s[c] = ""

    def _row_hash(row: pd.Series) -> str:
        parts = [str(row[c]).strip().lower() for c in cols]
        raw = "|".join(parts).encode("utf-8")
        return hashlib.sha256(raw).hexdigest()

    return s.apply(_row_hash, axis=1)


__all__ = ["compute_tx_id"]
