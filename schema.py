"""
schema.py
Defines the unified data schema used across all financial data sources.
"""

# Core standardized column structure for all transaction data
STANDARD_COLUMNS = [
    "date",             # Transaction date in ISO format
    "account_id",       # Unique identifier for the account
    "account_name",     # e.g. 'Checking Account', 'Visa Card'
    "account_type",     # e.g. 'checking', 'credit_card', 'investment'
    "description",      # Transaction description or reference
    "amount",           # Positive for income, negative for expense
    "currency",         # e.g. 'EUR', 'USD'
    "source",           # Identifier of data source (e.g. 'bank_a')
    "balance_after",    # Account balance after transaction (if available)
    "category",         # Placeholder for high-level category
    "subcategory",      # Placeholder for detailed category
    "counterparty_id",  # Name of the counterparty involved in the transaction
]

def validate_schema(df_columns: list[str]) -> bool:
    """
    Validate that a DataFrame's columns align with the standard schema.
    Returns True if valid, False otherwise.
    """
    # Backwards-compatible simple boolean check. Prefer `validate_columns` for details.
    result = validate_columns(df_columns)
    if result["missing"]:
        print(f"⚠️ Missing columns: {result['missing']}")
        return False
    return True


def validate_columns(
    df_or_columns,
    required_columns: list[str] | None = None,
    allow_extra: bool = True,
    raise_on_missing: bool = False,
) -> dict:
    """
    Validate a DataFrame or an iterable of column names against the standard schema.

    Parameters
    - df_or_columns: a pandas.DataFrame or an iterable/list of column names
    - required_columns: list of required column names (defaults to `STANDARD_COLUMNS`)
    - allow_extra: if False, extra columns will cause `valid` to be False
    - raise_on_missing: if True, raises ValueError when required columns are missing

    Returns a dict with keys:
    - valid: bool
    - missing: list of missing required columns
    - extra: list of columns present but not in required_columns

    Example:
        validate_columns(df)
        validate_columns(['date','amount','foo'], allow_extra=False)
    """
    # Avoid importing pandas at module import time; accept either DataFrame-like or list
    if required_columns is None:
        required_columns = STANDARD_COLUMNS

    # Determine columns list
    try:
        # If it's a DataFrame-like object with `.columns`
        cols = list(df_or_columns.columns)  # type: ignore[attr-defined]
    except Exception:
        # Fallback: assume iterable of str
        cols = list(df_or_columns)

    missing = [c for c in required_columns if c not in cols]
    extra = [c for c in cols if c not in required_columns]

    valid = (len(missing) == 0) and (allow_extra or len(extra) == 0)

    if missing and raise_on_missing:
        raise ValueError(f"Missing required columns: {missing}")

    return {"valid": valid, "missing": missing, "extra": extra}
