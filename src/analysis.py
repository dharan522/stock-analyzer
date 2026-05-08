"""
src/analysis.py — Portfolio-level statistics, signal generation, and comparison.
"""
import pandas as pd
import numpy as np
from src.indicators import add_all_indicators, daily_returns


# ── Summary statistics for one symbol ─────────────────────────────────────
def summary_stats(df: pd.DataFrame) -> dict:
    """
    Given a single-symbol OHLCV DataFrame, return key performance metrics.
    """
    close = df["Close"]
    ret   = daily_returns(close).dropna()

    start_price = close.iloc[0]
    end_price   = close.iloc[-1]
    total_return = (end_price - start_price) / start_price * 100

    # Annualised metrics (252 trading days)
    ann_return = ((1 + ret.mean()) ** 252 - 1) * 100
    ann_vol    = ret.std() * np.sqrt(252) * 100
    sharpe     = (ann_return / ann_vol) if ann_vol != 0 else 0.0

    # Max drawdown
    cumulative = (1 + ret).cumprod()
    rolling_max = cumulative.cummax()
    drawdown    = (cumulative - rolling_max) / rolling_max
    max_drawdown = drawdown.min() * 100

    return {
        "Symbol":            df["Symbol"].iloc[0],
        "Start Date":        str(df["Date"].iloc[0].date()),
        "End Date":          str(df["Date"].iloc[-1].date()),
        "Start Price":       round(start_price, 2),
        "End Price":         round(end_price, 2),
        "Total Return (%)":  round(total_return, 2),
        "Ann. Return (%)":   round(ann_return, 2),
        "Ann. Volatility (%)": round(ann_vol, 2),
        "Sharpe Ratio":      round(sharpe, 3),
        "Max Drawdown (%)":  round(max_drawdown, 2),
        "Avg Daily Vol":     int(df["Volume"].mean()),
        "Total Trading Days": len(df),
    }


# ── Compare multiple symbols ───────────────────────────────────────────────
def compare_symbols(df: pd.DataFrame, symbols: list) -> pd.DataFrame:
    """Return a summary stats table for multiple symbols."""
    rows = []
    for sym in symbols:
        sym_df = df[df["Symbol"] == sym]
        rows.append(summary_stats(sym_df))
    return pd.DataFrame(rows).set_index("Symbol")


# ── Correlation matrix of closing prices ──────────────────────────────────
def correlation_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """Correlation matrix of daily returns across all symbols."""
    pivoted = df.pivot(index="Date", columns="Symbol", values="Close")
    returns = pivoted.pct_change().dropna()
    return returns.corr().round(4)


# ── Buy/Sell signal generation ─────────────────────────────────────────────
def generate_signals(df: pd.DataFrame) -> pd.DataFrame:
    """
    Simple crossover strategy: SMA20 crosses SMA50.
    Signal: +1 = BUY, -1 = SELL, 0 = HOLD
    Returns df with extra columns: Signal, Signal_Label
    """
    enriched = add_all_indicators(df.copy())
    enriched["Signal"] = 0

    cross_above = (enriched["SMA_20"] > enriched["SMA_50"]) & \
                  (enriched["SMA_20"].shift(1) <= enriched["SMA_50"].shift(1))
    cross_below = (enriched["SMA_20"] < enriched["SMA_50"]) & \
                  (enriched["SMA_20"].shift(1) >= enriched["SMA_50"].shift(1))

    enriched.loc[cross_above, "Signal"] = 1
    enriched.loc[cross_below, "Signal"] = -1

    signal_map = {1: "BUY", -1: "SELL", 0: "HOLD"}
    enriched["Signal_Label"] = enriched["Signal"].map(signal_map)
    return enriched


# ── RSI-based signals ──────────────────────────────────────────────────────
def rsi_signals(df: pd.DataFrame) -> pd.DataFrame:
    """
    RSI strategy: RSI < 30 → BUY, RSI > 70 → SELL.
    """
    enriched = add_all_indicators(df.copy())
    enriched["RSI_Signal"] = "HOLD"
    enriched.loc[enriched["RSI"] < 30, "RSI_Signal"] = "BUY (oversold)"
    enriched.loc[enriched["RSI"] > 70, "RSI_Signal"] = "SELL (overbought)"
    return enriched


# ── Portfolio return simulation ───────────────────────────────────────────
def portfolio_returns(df: pd.DataFrame, symbols: list,
                      weights: list = None) -> pd.Series:
    """
    Simulate equal-weighted (or custom-weighted) portfolio daily returns.
    """
    if weights is None:
        weights = [1 / len(symbols)] * len(symbols)
    assert abs(sum(weights) - 1.0) < 1e-6, "Weights must sum to 1"

    pivoted = df.pivot(index="Date", columns="Symbol", values="Close")[symbols]
    returns = pivoted.pct_change().dropna()
    portfolio = (returns * weights).sum(axis=1)
    portfolio.name = "Portfolio"
    return portfolio
