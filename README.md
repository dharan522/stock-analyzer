# 📈 Stock Market Data Analyzer

A complete Python project that parses historical OHLCV stock data, computes technical indicators, generates buy/sell signals, and produces publication-quality charts — all running locally with no paid APIs.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)
![pandas](https://img.shields.io/badge/pandas-2.0%2B-green)
![matplotlib](https://img.shields.io/badge/matplotlib-3.7%2B-orange)
![Tests](https://img.shields.io/badge/tests-25%20passing-brightgreen)
![License](https://img.shields.io/badge/license-MIT-blue)

---

## Features

- **5 Technical Indicators** — SMA, EMA, RSI, MACD, Bollinger Bands
- **2 Signal Strategies** — SMA crossover (trend-following) + RSI (mean-reversion)
- **6 Chart Types** — Price/MA, RSI, MACD, Signals, Correlation heatmap, Normalised comparison
- **Portfolio Analytics** — Sharpe ratio, max drawdown, annualised return & volatility
- **Synthetic Dataset** — 1305 rows of realistic OHLCV data for AAPL, GOOGL, TSLA, MSFT, AMZN
- **25 Unit Tests** — Full pytest coverage of indicators, signals, and data loading
- **CLI Interface** — Flexible command-line interface for any symbol or chart type

---

## Project Structure

```
stock_analyzer/
├── data/
│   ├── generate_data.py    # Synthetic dataset generator
│   └── stocks.csv          # Generated OHLCV data (1305 rows)
├── src/
│   ├── __init__.py
│   ├── loader.py           # CSV loading & validation
│   ├── indicators.py       # SMA, EMA, RSI, MACD, Bollinger Bands
│   ├── analysis.py         # Summary stats, signals, correlation
│   └── visualizer.py       # All matplotlib charts
├── tests/
│   └── test_indicators.py  # 25 pytest unit tests
├── outputs/                # Generated charts (auto-created)
├── docs/
│   └── LOGBOOK.md          # Step-by-step lab logbook
├── main.py                 # CLI entry point
├── requirements.txt
├── .github/
│   └── workflows/
│       └── ci.yml          # GitHub Actions CI
└── README.md
```

---

## Quick Start

```bash
# 1. Clone and enter
git clone https://github.com/YOUR_USERNAME/stock_analyzer.git
cd stock_analyzer

# 2. Install dependencies
pip install -r requirements.txt

# 3. Generate synthetic data
python data/generate_data.py

# 4. Run full analysis
python main.py

# 5. Analyse a single stock
python main.py --symbol AAPL

# 6. Compare all stocks
python main.py --compare

# 7. Export CSV report
python main.py --report

# 8. Run tests
pytest tests/ -v
```

---

## Technical Indicators

| Indicator | Parameters | Usage |
|-----------|-----------|-------|
| SMA | window = 20, 50 | Trend direction |
| EMA | window = 20 | Responsive trend |
| RSI | period = 14 | Overbought / oversold |
| MACD | 12, 26, 9 | Momentum crossover |
| Bollinger Bands | window = 20, 2σ | Volatility & mean-reversion |

---

## Trading Signals

**SMA Crossover:** BUY when SMA20 crosses above SMA50; SELL when it crosses below.

**RSI:** BUY when RSI < 30 (oversold); SELL when RSI > 70 (overbought).

---

## Sample Output

```
══════════════════════════════════════════════════════════
  Multi-Stock Comparison
══════════════════════════════════════════════════════════
        Total Return (%)  Sharpe Ratio  Max Drawdown (%)
Symbol
AAPL               23.83         1.791             -8.97
GOOGL              26.73         1.730            -13.51
MSFT               16.96         1.563             -6.64
TSLA               11.65         0.566            -22.81
AMZN               -0.93         0.040            -14.43
```

---

## Architecture

```
CSV Data → loader.py → indicators.py → analysis.py → visualizer.py → PNG charts
                                     ↓
                               main.py (CLI)
                                     ↓
                          outputs/ (charts + reports)
```

---

## Tech Stack

- **Python 3.10+** — Core language
- **pandas** — Data loading, manipulation, time-series
- **NumPy** — Vectorised indicator math
- **matplotlib** — All charts and visualisations
- **pytest** — Unit testing

---

## Extending the Project

- Add live data via `yfinance` (replace CSV loader)
- Add a Streamlit dashboard (`streamlit run app.py`)
- Implement backtesting: simulate buy/sell signals on historical data
- Add more indicators: ATR, OBV, Stochastic RSI

---

## License

MIT License — see [LICENSE](LICENSE) file.
