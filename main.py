"""Pipeline CLI: discover, map and persist source CSVs.

Usage examples:
  python main.py                 # list available mappers
  python main.py run bank_liga   # run full pipeline for bank_liga using data/raw/liga_bank
  python main.py run bank_liga path/to/rawdir  # run pipeline for a custom raw dir

The pipeline will:
 - read all CSVs in the source raw folder (skip empty files)
 - map each file using the registered mapper
 - concat and deduplicate
 - append only new rows to data/processed/<source_key>.csv
"""

from typing import List, Optional
import sys
import os

from data_sources import registry
from utils import io_utils
import pandas as pd

# balance calculation helpers
from transformations.calculate_balances import compute_running_balance, monthly_summary


RAW_FOLDER_OVERRIDES = {
    # mapper_key -> folder name (relative to data/raw)
    "bank_liga": "liga_bank",
}


def run_pipeline(mapper_key: str, raw_dir: Optional[str] = None) -> int:
    """Run full pipeline for mapper_key. Returns exit code-like int.

    If raw_dir is not provided, a default under data/raw will be used.
    """
    try:
        mapper = registry.get_mapper(mapper_key)
    except KeyError:
        print(f"Unknown mapper: {mapper_key}")
        return 3

    if raw_dir is None:
        folder = RAW_FOLDER_OVERRIDES.get(mapper_key, mapper_key)
        raw_dir = os.path.join("data", "raw", folder)

    print(f"Reading CSV files from: {raw_dir}")
    files = io_utils.list_csv_files_in_dir(raw_dir)
    non_empty_files = [p for p in files if os.path.getsize(p) > 0]
    print(f"Found {len(files)} csv files, {len(non_empty_files)} non-empty")

    if not non_empty_files:
        print("No data to process.")
        return 0

    df = io_utils.read_and_map_directory(raw_dir, mapper_fn=mapper, source_name=mapper_key)
    if df is None or df.empty:
        print("Mapped DataFrame is empty after reading all files.")
        return 0

    total_rows = len(df)
    appended = io_utils.persist_new_rows(df, source_key=mapper_key)
    print(f"Mapped {total_rows} rows (after dedupe). Appended {appended} new rows to processed store.")

    # Print running balance and monthly aggregates from the unified processed store
    try:
        _print_processed_summary()
    except Exception as exc:  # keep pipeline resilient
        print(f"Warning: failed to compute/print processed summary: {exc}")
    return 0


def ingest_all(raw_root: str = "data/raw") -> int:
    """Read all raw subfolders, map with registered mappers, and persist into unified store.

    This will iterate over all registered mapper keys, look for a matching folder
    under `raw_root` (using RAW_FOLDER_OVERRIDES), map all files in each folder,
    concatenate results and persist only rows not yet present in the central
    Parquet store.
    """
    print(f"Scanning raw root: {raw_root}")
    mapper_keys = list(registry.list_mappers().keys())
    dfs = []
    processed_files = 0
    mapped_files = 0
    for key in mapper_keys:
        folder = RAW_FOLDER_OVERRIDES.get(key, key)
        raw_dir = os.path.join(raw_root, folder)
        if not os.path.isdir(raw_dir):
            continue
        files = io_utils.list_csv_files_in_dir(raw_dir)
        processed_files += len(files)
        if not files:
            continue
        mapper = registry.get_mapper(key)
        df = io_utils.read_and_map_directory(raw_dir, mapper_fn=mapper, source_name=key)
        if isinstance(df, list):
            # defensive: if mapper returned list of dfs
            for d in df:
                if isinstance(d, type(df)) and not d.empty:
                    dfs.append(d)
        elif df is not None and not df.empty:
            dfs.append(df)
            mapped_files += 1

    if not dfs:
        print("No mapped data found under raw root.")
        return 0

    combined = pd.concat(dfs, ignore_index=True, sort=False)
    combined = combined.drop_duplicates().reset_index(drop=True)

    total_rows = len(combined)
    appended = io_utils.persist_new_rows(combined, source_key="bulk_import")
    print(f"Processed {processed_files} raw files across {len(mapper_keys)} mappers."
          f" Mapped sources: {len(dfs)}; combined rows: {total_rows}; appended: {appended}.")

    # Print running balance and monthly aggregates from the unified processed store
    try:
        _print_processed_summary()
    except Exception as exc:
        print(f"Warning: failed to compute/print processed summary: {exc}")
    return 0


def _print_processed_summary(processed_path: str = "data/processed/transactions.parquet", group_by: str = "account_name", tail: int = 5) -> None:
    """Read unified processed store, compute running balances and print a short summary.

    This is deliberately tolerant: if the processed store doesn't exist or is empty
    we print a short message instead of raising.
    """
    if not os.path.exists(processed_path) or os.path.getsize(processed_path) == 0:
        print("No processed store found to summarize.")
        return

    try:
        df = pd.read_parquet(processed_path)
    except Exception as exc:
        print(f"Unable to read processed store '{processed_path}': {exc}")
        return

    if df is None or df.empty:
        print("Processed store is empty.")
        return

    # compute running balances (this function will not overwrite existing balance_after)
    df_bal = compute_running_balance(df, group_by=group_by)

    # print compact summary
    print("-- Processed store summary --")
    print(f"Total transactions: {len(df_bal)}")
    if "account_name" in df_bal.columns:
        print(f"Accounts: {df_bal['account_name'].nunique()} (sample: {list(df_bal['account_name'].unique()[:5])})")

    # monthly aggregates
    agg = monthly_summary(df_bal)
    if not agg.empty:
        print("Monthly aggregates (year-month : amount_sum):")
        # print a few rows
        for _, row in agg.sort_values(["year", "month"]).head(12).iterrows():
            print(f"  {int(row['year'])}-{int(row['month']):02d}: {row['amount_sum']:.2f}")

    # show last few transactions with balance_after if present
    print(f"Last {tail} transactions (balance_after shown if available):")
    display_cols = [c for c in ["date", "description", "amount", "balance_after"] if c in df_bal.columns]
    print(df_bal[display_cols].tail(tail).to_string(index=False))
    print("-- end summary --")


def main(argv: List[str] | None = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    if not argv:
        print("Available mappers:")
        for k, desc in registry.list_mappers().items():
            print(f"  {k}: {desc}")
        print("\nRun: python main.py run <mapper_key> [raw_dir]")
        return 0

    if argv[0] == "run":
        if len(argv) < 2:
            print("Usage: python main.py run <mapper_key> [raw_dir]")
            return 2
        mapper_key = argv[1]
        raw_dir = argv[2] if len(argv) > 2 else None
        return run_pipeline(mapper_key, raw_dir)

    if argv[0] in ("ingest-all", "ingest_all", "run-all", "run_all"):
        # optional raw_root argument
        raw_root = argv[1] if len(argv) > 1 else "data/raw"
        return ingest_all(raw_root)

    # backward-compatible: allow calling with mapper_key directly
    return run_pipeline(argv[0], argv[1] if len(argv) > 1 else None)


if __name__ == "__main__":
    raise SystemExit(main())