"""
src/indicators.py — Technical indicators: SMA, EMA, RSI, MACD, Bollinger Bands.
All functions take a pd.Series of closing prices and return a pd.Series or pd.DataFrame.
"""
import pandas as pd
import numpy as np


# ── Simple Moving Average ──────────────────────────────────────────────────
def sma(close: pd.Series, window: int) -> pd.Series:
    """Simple Moving Average over `window` periods."""
    return close.rolling(window=window, min_periods=window).mean().rename(f"SMA_{window}")


# ── Exponential Moving Average ─────────────────────────────────────────────
def ema(close: pd.Series, window: int) -> pd.Series:
    """Exponential Moving Average over `window` periods."""
    return close.ewm(span=window, adjust=False).mean().rename(f"EMA_{window}")


# ── Relative Strength Index ────────────────────────────────────────────────
def rsi(close: pd.Series, period: int = 14) -> pd.Series:
    """
    RSI (Wilder's smoothing method).
    Values above 70 → overbought; below 30 → oversold.
    """
    delta = close.diff()
    gain  = delta.clip(lower=0)
    loss  = (-delta).clip(lower=0)

    avg_gain = gain.ewm(alpha=1 / period, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1 / period, adjust=False).mean()

    rs = avg_gain / avg_loss.replace(0, np.nan)
    return (100 - (100 / (1 + rs))).rename("RSI")


# ── MACD ───────────────────────────────────────────────────────────────────
def macd(close: pd.Series,
         fast: int = 12,
         slow: int = 26,
         signal: int = 9) -> pd.DataFrame:
    """
    MACD indicator.
    Returns DataFrame with columns: MACD, Signal, Histogram.
    """
    ema_fast   = ema(close, fast)
    ema_slow   = ema(close, slow)
    macd_line  = (ema_fast - ema_slow).rename("MACD")
    signal_line = macd_line.ewm(span=signal, adjust=False).mean().rename("Signal")
    histogram   = (macd_line - signal_line).rename("Histogram")
    return pd.concat([macd_line, signal_line, histogram], axis=1)


# ── Bollinger Bands ────────────────────────────────────────────────────────
def bollinger_bands(close: pd.Series,
                    window: int = 20,
                    num_std: float = 2.0) -> pd.DataFrame:
    """
    Bollinger Bands: Middle (SMA), Upper, Lower.
    Price outside bands signals potential reversal.
    """
    middle = sma(close, window).rename("BB_Middle")
    std    = close.rolling(window=window, min_periods=window).std()
    upper  = (middle + num_std * std).rename("BB_Upper")
    lower  = (middle - num_std * std).rename("BB_Lower")
    return pd.concat([upper, middle, lower], axis=1)


# ── Daily Returns ──────────────────────────────────────────────────────────
def daily_returns(close: pd.Series) -> pd.Series:
    """Percentage daily returns."""
    return close.pct_change().rename("Daily_Return")


# ── Volatility (rolling std of returns) ───────────────────────────────────
def rolling_volatility(close: pd.Series, window: int = 20) -> pd.Series:
    """Annualised rolling volatility (√252 scaling)."""
    ret = daily_returns(close)
    return (ret.rolling(window).std() * np.sqrt(252)).rename(f"Volatility_{window}d")


# ── Add all indicators to a symbol DataFrame ──────────────────────────────
def add_all_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """
    Takes a single-symbol DataFrame with a 'Close' column,
    returns it enriched with all computed indicators.
    """
    close = df["Close"]
    indicators = pd.concat([
        sma(close, 20),
        sma(close, 50),
        ema(close, 20),
        rsi(close, 14),
        macd(close),
        bollinger_bands(close),
        daily_returns(close),
        rolling_volatility(close, 20),
    ], axis=1)
    return pd.concat([df.reset_index(drop=True), indicators], axis=1)
