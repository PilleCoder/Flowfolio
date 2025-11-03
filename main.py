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
    return 0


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

    # backward-compatible: allow calling with mapper_key directly
    return run_pipeline(argv[0], argv[1] if len(argv) > 1 else None)


if __name__ == "__main__":
    raise SystemExit(main())