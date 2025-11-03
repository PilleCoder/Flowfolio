"""
schema.py
Defines the unified data schema used across all financial data sources.
"""

# Core standardized column structure for all transaction data
STANDARD_COLUMNS = [
    "date",             # Transaction date in ISO format
    "account_name",     # e.g. 'Checking Account', 'Visa Card'
    "account_type",     # e.g. 'checking', 'credit_card', 'investment'
    "description",      # Transaction description or reference
    "amount",           # Positive for income, negative for expense
    "currency",         # e.g. 'EUR', 'USD'
    "source",           # Identifier of data source (e.g. 'bank_a')
    "balance_after",    # Account balance after transaction (if available)
    "category",         # Placeholder for high-level category
    "subcategory",      # Placeholder for detailed category
]

def validate_schema(df_columns: list[str]) -> bool:
    """
    Validate that a DataFrame's columns align with the standard schema.
    Returns True if valid, False otherwise.
    """
    missing = [col for col in STANDARD_COLUMNS if col not in df_columns]
    if missing:
        print(f"⚠️ Missing columns: {missing}")
        return False
    return True
