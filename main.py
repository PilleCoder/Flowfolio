"""Tiny CLI to run mappers from the registry.

Usage:
    python main.py                 # lists available mappers
    python main.py <mapper_key> <path/to/file>

This is intentionally small — useful for manual checks during development.
"""

from typing import List
import sys

from data_sources import registry


def main(argv: List[str] | None = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    if not argv:
        print("Available mappers:")
        for k, desc in registry.list_mappers().items():
            print(f"  {k}: {desc}")
        return 0

    if len(argv) < 2:
        print("Usage: python main.py <mapper_key> <path/to/file>")
        return 2

    mapper_key, path = argv[0], argv[1]
    try:
        mapper = registry.get_mapper(mapper_key)
    except KeyError:
        print(f"Unknown mapper: {mapper_key}")
        return 3

    print(f"Running mapper '{mapper_key}' on: {path}")
    df = mapper(path)
    print(df.head().to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())