"""
Stock Market Data Analyzer - Core Analysis Engine
Author: Your Name
"""

import pandas as pd
import numpy as np
from pathlib import Path


class StockAnalyzer:
    """Loads stock CSV data and computes technical indicators + statistics."""

    def __init__(self, filepath: str):
        self.filepath = Path(filepath)
        self.df = self._load_data()

    def _load_data(self) -> pd.DataFrame:
        df = pd.read_csv(self.filepath, parse_dates=["Date"])
        df.sort_values(["Symbol", "Date"], inplace=True)
        df.reset_index(drop=True, inplace=True)
        return df

    def get_symbols(self) -> list:
        return sorted(self.df["Symbol"].unique().tolist())

    def get_stock(self, symbol: str) -> pd.DataFrame:
        return self.df[self.df["Symbol"] == symbol].copy().reset_index(drop=True)

    # ── Technical Indicators ────────────────────────────────────────────────

    def moving_average(self, symbol: str, window: int = 20) -> pd.Series:
        df = self.get_stock(symbol)
        return df["Close"].rolling(window=window).mean()

    def exponential_moving_average(self, symbol: str, span: int = 20) -> pd.Series:
        df = self.get_stock(symbol)
        return df["Close"].ewm(span=span, adjust=False).mean()

    def rsi(self, symbol: str, period: int = 14) -> pd.Series:
        df = self.get_stock(symbol)
        delta = df["Close"].diff()
        gain = delta.clip(lower=0)
        loss = -delta.clip(upper=0)
        avg_gain = gain.ewm(com=period - 1, min_periods=period).mean()
        avg_loss = loss.ewm(com=period - 1, min_periods=period).mean()
        rs = avg_gain / avg_loss
        return 100 - (100 / (1 + rs))

    def bollinger_bands(self, symbol: str, window: int = 20, num_std: float = 2.0):
        df = self.get_stock(symbol)
        mid = df["Close"].rolling(window).mean()
        std = df["Close"].rolling(window).std()
        return mid, mid + num_std * std, mid - num_std * std

    def macd(self, symbol: str, fast: int = 12, slow: int = 26, signal: int = 9):
        df = self.get_stock(symbol)
        ema_fast = df["Close"].ewm(span=fast, adjust=False).mean()
        ema_slow = df["Close"].ewm(span=slow, adjust=False).mean()
        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=signal, adjust=False).mean()
        histogram = macd_line - signal_line
        return macd_line, signal_line, histogram

    def daily_returns(self, symbol: str) -> pd.Series:
        df = self.get_stock(symbol)
        return df["Close"].pct_change() * 100

    def volatility(self, symbol: str, window: int = 20) -> float:
        returns = self.daily_returns(symbol).dropna()
        return float(returns.rolling(window).std().iloc[-1])

    # ── Summary Statistics ───────────────────────────────────────────────────

    def summary(self, symbol: str) -> dict:
        df = self.get_stock(symbol)
        returns = self.daily_returns(symbol).dropna()
        rsi_series = self.rsi(symbol).dropna()

        start_price = float(df["Close"].iloc[0])
        end_price = float(df["Close"].iloc[-1])
        total_return = ((end_price - start_price) / start_price) * 100

        return {
            "symbol": symbol,
            "start_date": str(df["Date"].iloc[0].date()),
            "end_date": str(df["Date"].iloc[-1].date()),
            "start_price": round(start_price, 2),
            "end_price": round(end_price, 2),
            "high": round(float(df["High"].max()), 2),
            "low": round(float(df["Low"].min()), 2),
            "total_return_pct": round(total_return, 2),
            "avg_daily_return_pct": round(float(returns.mean()), 4),
            "volatility_pct": round(float(returns.std()), 4),
            "sharpe_ratio": round(float(returns.mean() / returns.std()) * np.sqrt(252), 4),
            "avg_volume": int(df["Volume"].mean()),
            "latest_rsi": round(float(rsi_series.iloc[-1]), 2) if len(rsi_series) > 0 else None,
            "rsi_signal": self._rsi_signal(float(rsi_series.iloc[-1])) if len(rsi_series) > 0 else "N/A",
        }

    def _rsi_signal(self, rsi_val: float) -> str:
        if rsi_val >= 70:
            return "OVERBOUGHT"
        elif rsi_val <= 30:
            return "OVERSOLD"
        else:
            return "NEUTRAL"

    def compare_stocks(self) -> pd.DataFrame:
        rows = [self.summary(s) for s in self.get_symbols()]
        return pd.DataFrame(rows).set_index("symbol")

    def export_indicators(self, symbol: str, output_path: str):
        df = self.get_stock(symbol)
        df["MA_20"] = self.moving_average(symbol, 20)
        df["EMA_20"] = self.exponential_moving_average(symbol, 20)
        df["RSI_14"] = self.rsi(symbol, 14)
        df["Daily_Return"] = self.daily_returns(symbol)
        macd_line, signal_line, hist = self.macd(symbol)
        df["MACD"] = macd_line
        df["MACD_Signal"] = signal_line
        df["MACD_Hist"] = hist
        mid, upper, lower = self.bollinger_bands(symbol)
        df["BB_Mid"] = mid
        df["BB_Upper"] = upper
        df["BB_Lower"] = lower
        df.to_csv(output_path, index=False)
        return output_path
