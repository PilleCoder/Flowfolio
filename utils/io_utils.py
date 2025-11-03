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

from .identity import compute_tx_id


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
    """Append only rows that are not already present in the single persistent store.

    The persistent store is a single Parquet file: <processed_dir>/transactions.parquet
    All sources are stored in the same file; the mapper should set a `source`
    column (this function will set it if missing).

    Returns: number of rows appended.
    """
    os.makedirs(processed_dir, exist_ok=True)
    processed_path = os.path.join(processed_dir, "transactions.parquet")

    if df_new is None or df_new.empty:
        return 0

    # Ensure source column exists so we can identify origin when storing in unified file
    if "source" not in df_new.columns:
        df_new = df_new.copy()
        df_new["source"] = source_key

    # Compute canonical transaction id for deduplication if missing
    if "tx_id" not in df_new.columns:
        df_new = df_new.copy()
        df_new["tx_id"] = compute_tx_id(df_new)

    # Normalize column ordering for deterministic comparison
    df_new_cmp = df_new.copy()
    df_new_cmp.columns = [str(c) for c in df_new_cmp.columns]
    cols = sorted(df_new_cmp.columns.tolist())
    df_new_cmp = df_new_cmp[cols]

    # Read existing unified store if present and use tx_id for dedupe when available
    if os.path.exists(processed_path) and os.path.getsize(processed_path) > 0:
        try:
            df_existing = pd.read_parquet(processed_path)
        except Exception:
            # fall back to empty DataFrame on read errors
            df_existing = pd.DataFrame(columns=df_new.columns)

        if not df_existing.empty:
            # Ensure existing has tx_id; compute if missing
            if "tx_id" not in df_existing.columns:
                df_existing = df_existing.copy()
                df_existing["tx_id"] = compute_tx_id(df_existing)

            existing_ids = set(df_existing["tx_id"].dropna().astype(str).tolist())
            # select rows that are not present in existing_ids
            mask_new = ~df_new["tx_id"].astype(str).isin(existing_ids)
            to_append = df_new[mask_new]
        else:
            to_append = df_new
    else:
        to_append = df_new

    if to_append is None or to_append.empty:
        return 0

    # Combine with existing data if present
    if os.path.exists(processed_path) and os.path.getsize(processed_path) > 0:
        try:
            df_existing = pd.read_parquet(processed_path)
            out = pd.concat([df_existing, to_append], ignore_index=True, sort=False)
        except Exception:
            out = to_append
    else:
        out = to_append

    # Final dedupe to be safe
    out = out.drop_duplicates().reset_index(drop=True)

    # Write unified Parquet (use pyarrow engine if available)
    try:
        out.to_parquet(processed_path, index=False, engine="pyarrow")
    except Exception:
        # fallback to default engine/write if pyarrow not available
        out.to_parquet(processed_path, index=False)

    return len(to_append)
