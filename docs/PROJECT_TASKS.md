| Task ID   | Title                        | Description                                                                                       | Branch                          | Status |
| --------- | ---------------------------- | ------------------------------------------------------------------------------------------------- | ------------------------------- | ------ |
| **P1.1**  | Initialize Repository        | Create Git repo with `main` and `develop` branches.                                               | `feature/project-setup`         | done      |
| **P1.2**  | Setup Folder Structure       | Create project folders: `data_sources`, `transformations`, `utils`, `data/raw`, `data/processed`. | `feature/project-setup`         | Done      |
| **P1.3**  | Add README & .gitignore      | Write base README with description, usage, and add `.gitignore` for Python and data files.        | `feature/project-setup`         | Done      |
| **P1.4**  | Create Requirements          | Add `requirements.txt` with `pandas`, `numpy`, etc.                                               | `feature/project-setup`         | Done      |
| **P1.5**  | Pre-commit Hooks (Optional)  | Configure `black` and `isort` for consistent code formatting.                                     | `feature/project-setup`         | Done      |
| **P2.1**  | Define Central Schema        | Create `schema.py` and define `STANDARD_COLUMNS` list.                                            | `feature/schema-definition`     | Done      |
| **P2.2**  | Schema Validation Helper     | Add helper function to validate DataFrame columns.                                                | `feature/schema-definition`     | Done      |
| **P3.1**  | Liga Bank Mapper                | Implement `data_sources/bank_liga_mapper.py` to map raw CSV columns to standard schema.              | `feature/source-mappers`        | Done      |
| **P3.2**  | Miles and More Mapper            | Add another mapper `data_sources/miles_and_more_mapper.py`(for credit card) for extensibility.                                      | `feature/source-mappers`        | Done      |
| **P3.3**  | Mapper Registry              | Create a loader registry or config in `main.py` to easily add more sources.                       | `feature/source-mappers`        | Done      |
| **P4.1**  | Normalize Data               | Build `transformations/normalize.py` for sorting, cleaning, and deduplication.                    | `feature/transformations`       | Done      |
| **P4.2**  | Balance Calculation          | Implement `transformations/calculate_balances.py` to compute monthly and total balances.          | `feature/transformations`       | Done      |
| **P4.3**  | Placeholder Categorization   | Create `transformations/categorize.py` with placeholder columns (`category`, `subcategory`).      | `feature/transformations`       | Done      |
| **P4.4**  | Add Docstrings               | Document all transformation functions with clear purpose and input/output expectations.           | `feature/transformations`       | Done      |
| **P5.1**  | Create IO Utils              | Implement `utils/io_utils.py` for reading/writing CSV files and folder-level reading/mapping.     | `feature/io-utils`              | Done   |
| **P5.2**  | Add Directory Handling       | Ensure `read_and_map_directory()` and persistence create directories automatically.               | `feature/io-utils`              | Done   |
| **P5.3**  | Read & merge source folder   | Read all CSV files from a source folder (skip empty), map each file, concat and deduplicate.      | `feature/io-utils`              | Done   |
| **P5.4**  | Persist unified store (Parquet) | Store all processed data in a single Parquet file under `data/processed/transactions.parquet`. Append only new rows. | `feature/io-utils` | Done |
| **P5.5**  | Canonical identity key for dedupe | Compute deterministic `tx_id` from key columns and use it for deduplication when persisting.      | `feature/io-utils`              | Done   |
| **P5.6**  | Unit tests: io_utils & identity | Add unit tests for `utils/io_utils` and `utils/identity` covering multi-file reads, dedupe and persistence (use tmpdir fixtures). | `feature/tests-validation` | Done |
| **P5.7**  | Add `conftest.py` for tests  | Centralize test setup (project root on sys.path, tmpdir fixtures, reusable sample data).          | `feature/tests-validation`      | Done      |
| **P5.8**  | --dry-run option for pipeline | Add a `--dry-run` / `dry` mode to `main.py run` and `ingest-all` to preview appended rows without writing. | `feature/main-pipeline` | ⬜ |
| **P5.9**  | Atomic write of processed store | Make Parquet writes atomic: write to a temp file then rename into `data/processed/transactions.parquet`. | `feature/io-utils` | ⬜ |
| **P5.10** | Partition or index processed store (optional) | Optionally partition Parquet store by `source` or `year/month` for scale and faster queries. | `feature/io-utils` | ⬜ |
| **P5.11** | Logging and observability    | Add structured logging for pipeline steps and persistence; record metrics like files processed, rows mapped, rows appended. | `feature/io-utils` | ⬜ |
| **P5.12** | Docs: developer guide & architecture | Add developer guide explaining how to add new data sources and `docs/architecture.md`.    | `feature/docs-and-ci`           | ⬜      |
| **P5.13** | CI: linting & tests on PRs   | Configure GitHub Actions to run linters and pytest on pull requests and pushes.                  | `feature/docs-and-ci`           | ⬜      |
| **P5.14** | Release prep                 | Tag v0.1.0 once tests and CI are green; merge `develop` → `main`.                                 | `feature/docs-and-ci`           | ⬜      |
| **P7.1**  | Add Test Data                | Create sample CSVs under `data/raw/` for testing.                                                 | `feature/tests-validation`      | ⬜      |
| **P7.2**  | Write Unit Tests             | Add tests for schema, mappers, and transformations (e.g., via `pytest`).                          | `feature/tests-validation`      | ⬜      |
| **P7.3**  | Run Full Pipeline Test       | Execute full pipeline and verify correct output structure and calculations.                       | `feature/tests-validation`      | ⬜      |
| **P8.1**  | SQLite Schema                | Create `database.py` with schema for transactions, accounts, and categories.                      | `feature/sqlite-integration`    | ⬜      |
| **P8.2**  | Insert Data                  | Add functions to write unified data to SQLite database.                                           | `feature/sqlite-integration`    | ⬜      |
| **P8.3**  | Query Functions              | Add helper queries for monthly totals and balances.                                               | `feature/sqlite-integration`    | ⬜      |
| **P9.1**  | Rule-Based Categorization    | Implement JSON/CSV-based mapping for categories and subcategories.                                | `feature/categorization-engine` | ⬜      |
| **P9.2**  | ML Categorization (Optional) | Add optional machine learning model for transaction classification.                               | `feature/categorization-engine` | ⬜      |
| **P9.3**  | Category Config File         | Create config file for user-defined categories.                                                   | `feature/categorization-engine` | ⬜      |
| **P10.1** | Documentation                | Complete `README.md` and add `docs/architecture.md` for structure explanation.                    | `feature/docs-and-ci`           | ⬜      |
| **P10.2** | Developer Guide              | Add guide explaining how to add new data sources.                                                 | `feature/docs-and-ci`           | ⬜      |
| **P10.3** | Continuous Integration       | Configure GitHub Actions or GitLab CI for linting and testing.                                    | `feature/docs-and-ci`           | ⬜      |
| **P10.4** | Release v0.1.0               | Tag stable MVP release. Merge `develop` → `main`.                                                 | `feature/docs-and-ci`           | ⬜      |
