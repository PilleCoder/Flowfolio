"""Balance calculation helpers for transaction DataFrames.

This module contains minimal, well-documented helpers to compute running
balances and simple monthly aggregates. Implementations are intentionally
conservative and will not overwrite existing `balance_after` values if present.
"""
from __future__ import annotations

from typing import Optional

import pandas as pd


def compute_running_balance(df: pd.DataFrame, group_by: Optional[str] = "account_name", starting_balance: Optional[float] = None) -> pd.DataFrame:
    """Compute a running balance column `balance_after` for transactions.

    - If `balance_after` already exists, it is left untouched.
    - Otherwise compute cumulative sum of `amount` grouped by `group_by`.
    - If `starting_balance` is provided, it is added to the cumulative sums.

    Returns a copy of the DataFrame with `balance_after` column populated.
    """
    if df is None or df.empty:
        return df

    out = df.copy()

    if "balance_after" in out.columns and not out["balance_after"].isna().all():
        # existing balances present — do not overwrite
        return out

    if "amount" not in out.columns:
        out["balance_after"] = None
        return out

    # Ensure amount numeric
    out["amount"] = pd.to_numeric(out["amount"], errors="coerce").fillna(0.0)

    if group_by and group_by in out.columns:
        def _group_balance(g):
            start = starting_balance if starting_balance is not None else 0.0
            return (g["amount"].cumsum() + start)

        out["balance_after"] = out.groupby(group_by, sort=False).apply(lambda g: _group_balance(g)).reset_index(level=0, drop=True)
    else:
        start = starting_balance if starting_balance is not None else 0.0
        out["balance_after"] = out["amount"].cumsum() + start

    return out


def monthly_summary(df: pd.DataFrame, date_col: str = "date") -> pd.DataFrame:
    """Return simple monthly aggregates (sum of amount) grouped by year-month.

    Returns a DataFrame with columns: year, month, amount_sum.
    """
    if df is None or df.empty or date_col not in df.columns:
        return pd.DataFrame(columns=["year", "month", "amount_sum"])

    s = df.copy()
    s[date_col] = pd.to_datetime(s[date_col], errors="coerce")
    s = s.dropna(subset=[date_col])
    s["year"] = s[date_col].dt.year
    s["month"] = s[date_col].dt.month
    agg = s.groupby(["year", "month"], sort=False)["amount"].sum().reset_index()
    agg = agg.rename(columns={"amount": "amount_sum"})
    return agg


__all__ = ["compute_running_balance", "monthly_summary"]
