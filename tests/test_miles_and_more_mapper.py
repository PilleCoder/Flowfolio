import os
import sys

import pandas as pd

# Ensure project root is on sys.path so tests can import package modules
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from data_sources.miles_and_more_mapper import map_miles_csv
from schema import validate_columns


def test_map_miles_csv_smoke():
    # Use the sample CSV included in repo data/raw
    sample = os.path.join("data", "raw", "miles_and_more", "2025-11-03_Umsatzliste_Miles_&_More_Gold_Credit_Card_5310XXXXXXXX6519.csv")
    assert os.path.exists(sample), f"Sample file not found: {sample}"

    df = map_miles_csv(sample)

    # Should have the standard columns
    res = validate_columns(df)
    assert res["valid"], f"Schema validation failed: missing={res['missing']} extra={res['extra']}"

    # Basic checks on types
    assert pd.api.types.is_datetime64_any_dtype(df["date"]) or df["date"].isna().all()
    # At least one parsed amount expected in a real statement
    assert "amount" in df.columns
    assert df["amount"].notna().any()
