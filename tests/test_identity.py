import os
import sys
import pandas as pd

# ensure repo root on sys.path
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from utils.identity import compute_tx_id


def test_compute_tx_id_consistent():
    df = pd.DataFrame({
        "date": ["2025-01-01", "2025-01-02"],
        "amount": ["10.00", "-5.50"],
        "description": ["Coffee", "Grocery"],
        "account_name": ["acct1", "acct1"],
        "source": ["tests", "tests"],
    })

    ids1 = compute_tx_id(df)
    ids2 = compute_tx_id(df.copy())

    assert len(ids1) == 2
    # deterministic: recomputing on same data yields same values
    assert list(ids1) == list(ids2)


def test_compute_tx_id_handles_missing_columns():
    df = pd.DataFrame({"date": [None], "amount": [None], "description": [None]})
    ids = compute_tx_id(df)
    assert len(ids) == 1
    # should not be empty string
    assert ids[0] is not None
