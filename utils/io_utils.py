"""I/O utilities for reading source CSVs and merging to a persistent processed store.

Functions provided:
- list_csv_files_in_dir(dirpath)
- read_and_map_directory(dirpath, mapper_fn=None, source_name=None)
- persist_new_rows(df_new, source_key, processed_dir='data/processed')

This module keeps behavior conservative: it only appends rows that are not
present in the persistent CSV (comparison is row-wise on all columns).
"""
from __future__ import annotations

import os
from typing import Callable, Iterable, List, Optional

import pandas as pd


def list_csv_files_in_dir(dirpath: str) -> List[str]:
    """Return sorted list of CSV files under `dirpath`.

    Only top-level files are considered (no recursion).
    """
    if not os.path.isdir(dirpath):
        return []
    files = [os.path.join(dirpath, f) for f in os.listdir(dirpath) if f.lower().endswith(".csv")]
    return sorted(files)


def _is_non_empty_file(path: str) -> bool:
    try:
        return os.path.getsize(path) > 0
    except OSError:
        return False


def read_and_map_directory(dirpath: str, mapper_fn: Optional[Callable] = None, source_name: Optional[str] = None) -> pd.DataFrame:
    """Read all CSVs in `dirpath`, skip empty files, map them (if mapper_fn provided),
    concatenate and drop duplicates.

    mapper_fn is expected to accept (filepath_or_df, source_name) and return a DataFrame
    with consistent columns (ideally matching schema.STANDARD_COLUMNS).
    """
    files = list_csv_files_in_dir(dirpath)
    dfs: List[pd.DataFrame] = []
    for path in files:
        if not _is_non_empty_file(path):
            continue
        if mapper_fn:
            df = mapper_fn(path, source_name) if source_name is not None else mapper_fn(path)
        else:
            # conservative read: try semicolon first, then comma
            try:
                df = pd.read_csv(path, sep=";", dtype=str, encoding="utf-8")
            except Exception:
                df = pd.read_csv(path, dtype=str, encoding="utf-8")
        if df is None:
            continue
        if isinstance(df, pd.DataFrame) and not df.empty:
            dfs.append(df)

    if not dfs:
        # return empty DataFrame
        return pd.DataFrame()

    out = pd.concat(dfs, ignore_index=True, sort=False)
    out = out.drop_duplicates().reset_index(drop=True)
    return out


def persist_new_rows(df_new: pd.DataFrame, source_key: str, processed_dir: str = "data/processed") -> int:
    """Append only rows that are not already present in the processed store.

    The persistent store is a CSV file: <processed_dir>/<source_key>.csv

    Returns: number of rows appended.
    """
    os.makedirs(processed_dir, exist_ok=True)
    processed_path = os.path.join(processed_dir, f"{source_key}.csv")

    if df_new is None or df_new.empty:
        return 0

    # Normalize column ordering for comparison: sort columns alphabetically
    # (ensures deterministic comparison even if column order differs)
    df_new_cmp = df_new.copy()
    df_new_cmp.columns = [str(c) for c in df_new_cmp.columns]
    cols = sorted(df_new_cmp.columns.tolist())
    df_new_cmp = df_new_cmp[cols]

    if os.path.exists(processed_path):
        try:
            df_existing = pd.read_csv(processed_path, dtype=str)
        except Exception:
            # If existing file can't be read, treat as empty to avoid data loss
            df_existing = pd.DataFrame(columns=df_new_cmp.columns)
        if not df_existing.empty:
            df_existing.columns = [str(c) for c in df_existing.columns]
            # Align columns for comparison
            common_cols = sorted(set(df_existing.columns) & set(df_new_cmp.columns))
            if not common_cols:
                # No columns in common -> everything is new
                to_append = df_new
            else:
                # perform left-anti-join style comparison using merge indicator
                merged = df_new_cmp.merge(df_existing[common_cols].drop_duplicates(), how="left", on=common_cols, indicator=True)
                left_only = merged[merged["_merge"] == "left_only"].drop(columns=["_merge"])
                # left_only has only common_cols; map back to original new rows by index
                # We'll do this by inner join on common cols & drop duplicates to avoid overmatching
                if left_only.empty:
                    to_append = pd.DataFrame(columns=df_new.columns)
                else:
                    # Re-filter original df_new to rows that match left_only on common_cols
                    to_append = df_new.merge(left_only[common_cols].drop_duplicates(), how="inner", on=common_cols)
        else:
            to_append = df_new
    else:
        to_append = df_new

    if to_append is None or to_append.empty:
        return 0

    # Ensure processed CSV contains the superset of columns (preserve existing order if exists)
    if os.path.exists(processed_path) and os.path.getsize(processed_path) > 0:
        try:
            df_existing = pd.read_csv(processed_path, dtype=str)
            out = pd.concat([df_existing, to_append], ignore_index=True, sort=False)
        except Exception:
            out = to_append
    else:
        out = to_append

    # Final dedupe to be safe
    out = out.drop_duplicates().reset_index(drop=True)
    out.to_csv(processed_path, index=False)
    return len(to_append)
