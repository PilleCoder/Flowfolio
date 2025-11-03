"""Simple mapper registry for data_sources.

This registry maps a short source key to a callable that accepts (filepath_or_df,
source_name) and returns a pandas.DataFrame matching the canonical schema.

Keep this module intentionally small and import-safe.
"""
from typing import Callable, Dict

from .bank_liga_mapper import map_liga_csv
from .miles_and_more_mapper import map_miles_csv


MapperFn = Callable[[object, str], object]


_REGISTRY: Dict[str, Dict[str, object]] = {
    "bank_liga": {"fn": map_liga_csv, "description": "LIGA bank CSV mapper"},
    "miles_and_more": {"fn": map_miles_csv, "description": "Miles & More credit card CSV mapper"},
}


def list_mappers() -> Dict[str, str]:
    """Return a dict of mapper_key -> description."""
    return {k: v["description"] for k, v in _REGISTRY.items()}


def get_mapper(name: str) -> MapperFn:
    """Return the mapper function for `name` or raise KeyError."""
    entry = _REGISTRY.get(name)
    if not entry:
        raise KeyError(f"Mapper not found: {name}")
    return entry["fn"]


def register(name: str, fn: MapperFn, description: str = "") -> None:
    """Register a new mapper at runtime. Overwrites existing entry if present."""
    _REGISTRY[name] = {"fn": fn, "description": description}
