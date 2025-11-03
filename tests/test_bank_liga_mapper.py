import os
import sys

import pandas as pd

# Ensure project root is on sys.path so tests can import package modules
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from data_sources.bank_liga_mapper import map_liga_csv
from schema import validate_columns


def test_map_liga_csv_smoke():
    # Use the sample CSV included in repo data/raw
    sample = os.path.join("data", "raw", "liga_bank", "Umsaetze_DE15750903000003106667_2025.11.03.csv")
    assert os.path.exists(sample), f"Sample file not found: {sample}"

    df = map_liga_csv(sample)

    # Should have the standard columns
    res = validate_columns(df)
    assert res["valid"], f"Schema validation failed: missing={res['missing']} extra={res['extra']}"

    # Basic checks on types
    assert pd.api.types.is_datetime64_any_dtype(df["date"]) or df["date"].isna().all()
    assert "amount" in df.columns
