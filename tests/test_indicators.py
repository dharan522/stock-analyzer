"""
tests/test_indicators.py — Unit tests for technical indicators and analysis.
Run: pytest tests/ -v
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
import pandas as pd
import numpy as np
from src.indicators import sma, ema, rsi, macd, bollinger_bands, add_all_indicators
from src.analysis   import summary_stats, generate_signals, correlation_matrix
from src.loader     import load_data, get_symbol


# ── Fixtures ────────────────────────────────────────────────────────────────
@pytest.fixture
def sample_close():
    """50 periods of synthetic close prices."""
    np.random.seed(42)
    prices = 100 + np.cumsum(np.random.randn(50) * 2)
    return pd.Series(prices, name="Close")


@pytest.fixture
def sample_df():
    """Single-symbol DataFrame (AAPL) from the dataset."""
    df = load_data()
    return get_symbol(df, "AAPL")


# ── Indicator tests ──────────────────────────────────────────────────────────
class TestSMA:
    def test_returns_series(self, sample_close):
        result = sma(sample_close, 10)
        assert isinstance(result, pd.Series)

    def test_window_nans(self, sample_close):
        result = sma(sample_close, 20)
        assert result.iloc[:19].isna().all(), "First window-1 values should be NaN"
        assert result.iloc[19:].notna().all()

    def test_correct_value(self, sample_close):
        result = sma(sample_close, 5)
        expected = sample_close.iloc[0:5].mean()
        assert abs(result.iloc[4] - expected) < 1e-9

    def test_name(self, sample_close):
        assert sma(sample_close, 20).name == "SMA_20"


class TestEMA:
    def test_returns_series(self, sample_close):
        assert isinstance(ema(sample_close, 10), pd.Series)

    def test_no_nans(self, sample_close):
        # EMA with adjust=False fills from first value
        result = ema(sample_close, 20)
        assert result.notna().all()

    def test_name(self, sample_close):
        assert ema(sample_close, 12).name == "EMA_12"


class TestRSI:
    def test_range(self, sample_close):
        result = rsi(sample_close, 14).dropna()
        assert (result >= 0).all() and (result <= 100).all()

    def test_overbought_detection(self, sample_df):
        # RSI on real data should eventually reach high/low values
        from src.indicators import rsi
        result = rsi(sample_df["Close"], 14)
        assert result.max() > 60  # at some point it goes high

    def test_oversold_detection(self):
        falling = pd.Series([200 - i * 3 for i in range(50)])
        result = rsi(falling, 14).dropna()
        assert result.iloc[-1] < 30


class TestMACD:
    def test_returns_dataframe(self, sample_close):
        result = macd(sample_close)
        assert isinstance(result, pd.DataFrame)

    def test_columns(self, sample_close):
        result = macd(sample_close)
        assert set(result.columns) == {"MACD", "Signal", "Histogram"}

    def test_histogram_is_diff(self, sample_close):
        result = macd(sample_close).dropna()
        diff = (result["MACD"] - result["Signal"]).round(10)
        assert (diff - result["Histogram"].round(10)).abs().max() < 1e-8


class TestBollingerBands:
    def test_columns(self, sample_close):
        result = bollinger_bands(sample_close)
        assert set(result.columns) == {"BB_Upper", "BB_Middle", "BB_Lower"}

    def test_upper_gte_lower(self, sample_close):
        result = bollinger_bands(sample_close).dropna()
        assert (result["BB_Upper"] >= result["BB_Lower"]).all()


# ── Analysis tests ───────────────────────────────────────────────────────────
class TestSummaryStats:
    def test_keys(self, sample_df):
        stats = summary_stats(sample_df)
        expected_keys = {"Symbol", "Total Return (%)", "Sharpe Ratio", "Max Drawdown (%)"}
        assert expected_keys.issubset(stats.keys())

    def test_types(self, sample_df):
        stats = summary_stats(sample_df)
        assert isinstance(stats["Total Return (%)"], float)
        assert isinstance(stats["Sharpe Ratio"], float)


class TestSignals:
    def test_signal_values(self, sample_df):
        result = generate_signals(sample_df)
        assert set(result["Signal"].unique()).issubset({-1, 0, 1})

    def test_labels(self, sample_df):
        result = generate_signals(sample_df)
        assert set(result["Signal_Label"].unique()).issubset({"BUY", "SELL", "HOLD"})


class TestCorrelation:
    def test_shape(self):
        df = load_data()
        corr = correlation_matrix(df)
        n = len(df["Symbol"].unique())
        assert corr.shape == (n, n)

    def test_diagonal_ones(self):
        df = load_data()
        corr = correlation_matrix(df)
        assert (abs(corr.values.diagonal() - 1.0) < 1e-9).all()

    def test_symmetry(self):
        df = load_data()
        corr = correlation_matrix(df)
        assert (abs(corr - corr.T) < 1e-9).all(axis=None)


# ── Loader tests ─────────────────────────────────────────────────────────────
class TestLoader:
    def test_loads(self):
        df = load_data()
        assert len(df) > 0

    def test_required_columns(self):
        df = load_data()
        for col in ["Date", "Symbol", "Open", "High", "Low", "Close", "Volume"]:
            assert col in df.columns

    def test_unknown_symbol(self):
        df = load_data()
        with pytest.raises(ValueError, match="not found"):
            get_symbol(df, "XXXX")
