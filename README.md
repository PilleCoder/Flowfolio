<!-- Flowfolio: personal finance transaction unification and analysis pipeline -->
# Flowfolio

Flowfolio is a small ETL-style project to unify, normalize and analyze financial transactions from multiple sources (banks, credit cards, etc.). The repository is intentionally minimal and structured to make it easy to add new data source mappers and transformations.

## Status
This repository contains an early MVP scaffold: folder structure, basic helpers, and a pipeline entrypoint. See `docs/PROJECT_TASKS.md` for the project roadmap and task status.

## Quick start

1. Create a Python virtual environment and install dependencies (to be added to `requirements.txt`):

```powershell
python -m venv .venv
; .\.venv\Scripts\Activate.ps1
# then install packages, e.g.:
# pip install -r requirements.txt
```

2. Drop raw CSVs under `data/raw/` (one folder per source is recommended).

3. Run the pipeline (to be implemented in `main.py`):

```powershell
python main.py
```

## Repository layout

- `data/` — data files. `raw/`, `processed/`, and `logs/` are provided.
- `data_sources/` — mappers to convert provider-specific CSVs into the standard schema.
- `transformations/` — normalization, categorization, and balance calculations.
- `utils/` — IO helpers and small utilities.
- `docs/` — project docs and tasks.

## Contributing

Follow the tasks in `docs/PROJECT_TASKS.md`. Create feature branches from `develop` and open PRs targeting `develop`.

## Next steps
- Add `requirements.txt` with dependencies such as `pandas` and `numpy`.
- Implement mappers in `data_sources/` and transformations in `transformations/`.
- Add basic tests under a new `tests/` folder.

---
Licensed under MIT (placeholder).
