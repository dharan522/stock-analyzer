"""
src/loader.py — Loads and validates OHLCV CSV data into pandas DataFrames.
"""
import pandas as pd
import os

DEFAULT_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "stocks.csv")


def load_data(filepath: str = DEFAULT_PATH) -> pd.DataFrame:
    """
    Load stocks CSV, parse dates, sort, and basic validation.

    Returns:
        df (pd.DataFrame): columns = Date, Symbol, Open, High, Low, Close, Volume
    Raises:
        FileNotFoundError: if CSV is missing
        ValueError: if required columns are absent
    """
    required = {"Date", "Symbol", "Open", "High", "Low", "Close", "Volume"}

    if not os.path.exists(filepath):
        raise FileNotFoundError(
            f"Data file not found: {filepath}\n"
            "Run: python data/generate_data.py"
        )

    df = pd.read_csv(filepath, parse_dates=["Date"])

    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"CSV is missing required columns: {missing}")

    df.sort_values(["Symbol", "Date"], inplace=True)
    df.reset_index(drop=True, inplace=True)

    # Basic sanity checks
    assert (df["High"] >= df["Low"]).all(), "High < Low found in data — check CSV"
    assert (df["Volume"] > 0).all(),        "Non-positive volume found"

    return df


def get_symbol(df: pd.DataFrame, symbol: str) -> pd.DataFrame:
    """Return rows for a single ticker symbol."""
    sym_df = df[df["Symbol"] == symbol].copy()
    if sym_df.empty:
        available = df["Symbol"].unique().tolist()
        raise ValueError(f"Symbol '{symbol}' not found. Available: {available}")
    return sym_df.reset_index(drop=True)


def available_symbols(df: pd.DataFrame) -> list:
    return sorted(df["Symbol"].unique().tolist())
