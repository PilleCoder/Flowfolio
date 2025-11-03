"""data_sources.miles_and_more_mapper
Mapper for Miles & More credit card CSV exports -> STANDARD_COLUMNS DataFrame

This mapper handles files where the top of the CSV contains a title row and the
actual header is on a later row (common in card exports). It will try to detect
the header row automatically.
"""
from __future__ import annotations

import io
from typing import Iterable

import pandas as pd

from schema import STANDARD_COLUMNS


def _parse_decimal(value: object) -> float | None:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    s = str(value).strip()
    if s == "":
        return None
    s = s.replace(".", "").replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def _detect_header_row(path: str) -> int:
    """Return 0-based index of the header row containing expected column names.

    Falls back to 0 if not found.
    """
    candidates = ["Getätigt am", "Betrag", "Verwendungszweck", "Ausgeführt am"]
    account_id = None
    with open(path, "r", encoding="utf-8") as f:
        for i in range(10):
            line = f.readline()
            if not line:
                break
            if "Miles & More" in line:
                account_id = line.split(";")[-1].strip()
            if any(c in line for c in candidates):
                return i-1, account_id
    return 0, account_id


def map_miles_csv(filepath_or_df: str | pd.DataFrame, source_name: str = "miles_and_more") -> pd.DataFrame:
    """Map a Miles & More CSV file (or DataFrame) to the STANDARD_COLUMNS schema.

    The CSV typically uses semicolons and German decimals. The mapper will
    detect the header row automatically when given a file path.
    """
    if isinstance(filepath_or_df, pd.DataFrame):
        df = filepath_or_df.copy()
    else:
        header_row, account_id = _detect_header_row(filepath_or_df)
        df = pd.read_csv(filepath_or_df, sep=";", header=header_row, dtype=str, encoding="utf-8")

    # Normalize headers
    df.columns = [c.strip() for c in df.columns]

    # Common headers in the Miles CSV
    # Mapping from original LIGA CSV header -> target canonical column name (or None to ignore)
    SCHEMA_MAPPING = {
        'Getätigt am': 'date',
        'Ausgeführt am': None,
        'Betrag': 'amount',
        'Waehrung': 'currency',
        'Verwendungszweck': 'description',
        'Zahlungsart': None,
        'Status': None,
        'Betrag in Fremdwährung': None,
        'Waehrung': None,
        'Wechselkurs': None,
    }
    
    # Apply SCHEMA_MAPPING: copy source columns into canonical target columns when available
    for src_col, target_col in SCHEMA_MAPPING.items():
        if target_col is None:
            continue
        if src_col in df.columns:
            # create/overwrite the target column with the raw value from the source column
            df[target_col] = df[src_col]

    # Build canonical columns
    df["date"] = pd.to_datetime(df["date"].fillna(""), dayfirst=True, errors="coerce")
    
    # account_name: attempt to infer from file metadata (first column value sometimes contains card name)
    # If DataFrame contains an unnamed first row (title), it will be present as a value in the first column header row - skip this complex detection and use source_name
    df["account_name"] = source_name
    df["account_id"] = account_id

    # account_type: credit_card
    df["account_type"] = "credit_card"

    # amount: parse German decimal
    df["amount"] = df["amount"].apply(_parse_decimal)
    
    # balance_after not available in card statement
    df["balance_after"] = None

    # placeholders for category/subcategory
    df["category"] = None
    df["subcategory"] = None

    # Ensure all STANDARD_COLUMNS exist
    for col in STANDARD_COLUMNS:
        if col not in df.columns:
            df[col] = "" if col in ("account_name", "account_type", "description", "currency", "source", "category", "subcategory") else None

    out = df[STANDARD_COLUMNS].copy()
    return out


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        path = sys.argv[1]
        df = map_miles_csv(path)
        print(df.head().to_string(index=False))
