"""Placeholder categorization utilities.

This module provides a minimal `categorize_transactions` function that currently
acts as a placeholder: it ensures `category` and `subcategory` columns exist and
optionally applies a simple rule-based mapping if `rules` are provided.
"""
from __future__ import annotations

from typing import Dict, Optional

import pandas as pd


def categorize_transactions(df: pd.DataFrame, rules: Optional[Dict[str, str]] = None) -> pd.DataFrame:
    """Apply simple categorization rules to `description` column.

    rules is a dict mapping substring -> category. If a substring is found in
    the `description` (case-insensitive), the corresponding category is set.
    This is intentionally simple; a future task can replace it with a more
    robust rule engine or ML model.
    """
    out = df.copy()
    if "category" not in out.columns:
        out["category"] = None
    if "subcategory" not in out.columns:
        out["subcategory"] = None

    if rules:
        # lower descriptions for matching
        desc = out.get("description", pd.Series([""] * len(out))).astype(str).str.lower()
        for substr, cat in rules.items():
            mask = desc.str.contains(substr.lower(), na=False)
            out.loc[mask, "category"] = cat

    return out


__all__ = ["categorize_transactions"]
