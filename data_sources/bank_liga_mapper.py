"""data_sources.bank_liga_mapper
Mapper for LIGA BANK CSV exports -> STANDARD_COLUMNS DataFrame

Functions
- map_liga_csv(filepath_or_df, source_name='liga_bank') -> pandas.DataFrame
    Read a LIGA BANK CSV (semicolon separated, German decimals) or accept a DataFrame
    and return a DataFrame with columns matching schema.STANDARD_COLUMNS.
"""
from __future__ import annotations

from typing import Iterable

import pandas as pd

from schema import STANDARD_COLUMNS


def _parse_decimal(value: object) -> float | None:
    """Parse German-formatted decimals like '1.234,56' or '100,00' into float.

    Returns None if the value is missing/empty.
    """
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    s = str(value).strip()
    if s == "":
        return None
    # Remove thousand separators (.) and replace decimal comma with dot
    s = s.replace(".", "").replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def map_liga_csv(filepath_or_df: str | pd.DataFrame, source_name: str = "liga_bank") -> pd.DataFrame:
    """
    Map a LIGA BANK CSV file (or a DataFrame already read) to the STANDARD_COLUMNS schema.

    Parameters
    - filepath_or_df: path to semicolon-separated CSV or a pandas DataFrame with original columns
    - source_name: string to fill the `source` column in the output

    Returns a new DataFrame with columns in the order of `STANDARD_COLUMNS`.
    Missing columns from the schema are created with empty values.
    """
    if isinstance(filepath_or_df, pd.DataFrame):
        df = filepath_or_df.copy()
    else:
        # LIGA export uses semicolons and German decimal commas
        df = pd.read_csv(filepath_or_df, sep=";", dtype=str)

    # Normalize column names by stripping whitespace
    df.columns = [c.strip() for c in df.columns]

    # Mapping from original LIGA CSV header -> target canonical column name (or None to ignore)
    SCHEMA_MAPPING = {
        'Bezeichnung Auftragskonto': 'account_name',
        'IBAN Auftragskonto': 'account_id',
        'BIC Auftragskonto': None,
        'Bankname Auftragskonto': 'bank_name',
        # Prefer Valutadatum when present, but map both to a working date column
        'Buchungstag': 'date',
        'Valutadatum': 'date',
        'Name': None,
        'Zahlungsbeteiligter': None,
        'IBAN Zahlungsbeteiligter': 'counterparty_id',
        'BIC (SWIFT-Code) Zahlungsbeteiligter': None,
        'Buchungstext': None,
        'Verwendungszweck': 'description',
        'Betrag': 'amount',
        'Waehrung': 'currency',
        'Saldo nach Buchung': 'balance_after',
        'Bemerkung': None,
        'Gekennzeichneter Umsatz': None,
        'Glaeubiger ID': None,
        'Mandatsreferenz': None,
    }

    # Apply SCHEMA_MAPPING: copy source columns into canonical target columns when available
    for src_col, target_col in SCHEMA_MAPPING.items():
        if target_col is None:
            continue
        if src_col in df.columns:
            # create/overwrite the target column with the raw value from the source column
            df[target_col] = df[src_col]

    # Decide which date to use. If mapping already created a 'date' column, use it.
    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"].fillna("") , dayfirst=True, errors="coerce")
    else:
        date_col = None
        for candidate in ("Valutadatum", "Buchungstag", "Valuta", "Datum"):
            if candidate in df.columns:
                date_col = candidate
                break

        if date_col:
            # parse format like '03.11.2025'
            df["date"] = pd.to_datetime(df[date_col].fillna("") , dayfirst=True, errors="coerce")
        else:
            df["date"] = pd.NaT

    # account_type: simple normalization
    def _map_account_type(val: object) -> str:
        s = str(val).lower() if val is not None else ""
        if "kreditkartenkonto" in s or "credit" in s:
            return "credit_card"
        if "kontokorrent" in s or "girokonto" in s:
            return "checking"
        if "spar" in s or "deposit" in s:
            return "deposit"
        if "tagesgeld" in s:
            return "savings"
        return "other"

    # Try to infer account_type from account_name (if present)
    if "account_name" in df.columns and df["account_name"].notna().any():
        df["account_type"] = df["account_name"].apply(_map_account_type)
    else:
        df["account_type"] = "checking"

    df["amount"] = df["amount"].apply(_parse_decimal)
    df["currency"] = df["currency"].fillna("EUR")
    df["balance_after"] = df["balance_after"].apply(_parse_decimal)
    
    # category placeholders
    df["category"] = None
    df["subcategory"] = None

    # Ensure all STANDARD_COLUMNS exist in the resulting DataFrame
    for col in STANDARD_COLUMNS:
        if col not in df.columns:
            df[col] = "" if col in ("account_name", "account_type", "description", "currency", "source", "category", "subcategory") else None

    # Reorder columns to match the canonical order
    out = df[STANDARD_COLUMNS].copy()

    return out


if __name__ == "__main__":
    # Quick local smoke test when running the module directly
    import sys

    if len(sys.argv) > 1:
        path = sys.argv[1]
        print(f"Reading {path}")
        out = map_liga_csv(path)
        print(out.head().to_string(index=False))