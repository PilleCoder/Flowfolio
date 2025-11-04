import os
import sys
import pandas as pd

# ensure repo root on sys.path
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from utils import io_utils


def _write_csv(path: str, df: pd.DataFrame, sep: str = ","):
    df.to_csv(path, index=False, sep=sep)


def test_read_and_map_directory_and_persist(tmp_path):
    # create two small CSV files with slightly different rows (one duplicate)
    d1 = pd.DataFrame({"date": ["2025-01-01", "2025-01-02"], "amount": ["10.00", "-5.00"], "description": ["A", "B"]})
    d2 = pd.DataFrame({"date": ["2025-01-02", "2025-01-03"], "amount": ["-5.00", "20.00"], "description": ["B", "C"]})

    folder = tmp_path / "source"
    folder.mkdir()
    f1 = folder / "a.csv"
    f2 = folder / "b.csv"
    _write_csv(str(f1), d1)
    _write_csv(str(f2), d2)

    # read and map directory without a custom mapper (fall back to CSV reader)
    out = io_utils.read_and_map_directory(str(folder))
    # Expect three unique rows after concatenation and drop_duplicates
    assert len(out) == 3

    # Persist into a temporary processed dir
    processed_dir = str(tmp_path / "processed")
    appended = io_utils.persist_new_rows(out, source_key="unittest", processed_dir=processed_dir)
    assert appended == 3

    # Writing again the same data should append 0 rows (dedupe by tx_id)
    appended2 = io_utils.persist_new_rows(out, source_key="unittest", processed_dir=processed_dir)
    assert appended2 == 0

    # Now append a new row and ensure it is appended
    extra = pd.DataFrame({"date": ["2025-01-04"], "amount": ["7.50"], "description": ["D"]})
    out2 = pd.concat([out, extra], ignore_index=True, sort=False)
    appended3 = io_utils.persist_new_rows(out2, source_key="unittest", processed_dir=processed_dir)
    # Determine expected appended rows by comparing tx_ids between out2 and existing persisted store
    existing = pd.read_parquet(os.path.join(processed_dir, "transactions.parquet"))
    existing_ids = set(existing.get("tx_id", pd.Series(dtype=object)).astype(str).tolist())
    candidate_ids = io_utils.compute_tx_id(out2) if hasattr(io_utils, "compute_tx_id") else None
    # Fallback: compute ids via utils.identity if available
    if candidate_ids is None:
        try:
            from utils.identity import compute_tx_id as _compute

            candidate_ids = _compute(out2)
        except Exception:
            candidate_ids = pd.Series([None] * len(out2))

    expected_new = sum(1 for v in candidate_ids.astype(str) if v not in existing_ids)
    assert appended3 == expected_new
