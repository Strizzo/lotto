import pandas as pd
from lotto.constants import NUMBERS_PER_DRAW

def load_data(filepath):
    """Load historical Italian Lotto data from a CSV file."""
    df = pd.read_csv(filepath)
    # Ensure date is parsed correctly
    df['date'] = pd.to_datetime(df['date'])
    return df

def preprocess_data(df):
    """Preprocess the data to ensure it's in the correct format."""
    # Ensure numbers are integers
    for i in range(1, NUMBERS_PER_DRAW + 1):
        col_name = f'number{i}'
        if col_name in df.columns:
            df[col_name] = df[col_name].astype(int)

    # Filter out invalid rows (zeros or numbers outside 1-90 range)
    # This handles historical data where some wheels didn't exist yet
    valid_mask = True
    for i in range(1, NUMBERS_PER_DRAW + 1):
        col_name = f'number{i}'
        if col_name in df.columns:
            valid_mask = valid_mask & (df[col_name] >= 1) & (df[col_name] <= 90)

    rows_before = len(df)
    df = df[valid_mask].copy()
    rows_after = len(df)

    if rows_before != rows_after:
        print(f"Data cleaning: removed {rows_before - rows_after} invalid rows (zeros or out-of-range numbers)")

    # Sort by date (most recent first)
    df = df.sort_values('date', ascending=False)

    return df

def load_and_preprocess(filepath):
    """Load and preprocess data in a single function."""
    df = load_data(filepath)
    return preprocess_data(df)