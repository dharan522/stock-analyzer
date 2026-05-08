# Lab Logbook — Stock Market Data Analyzer
**Branch:** Computer Science & Engineering (CSE)
**Role Target:** Python Developer
**Duration:** 12 days (estimated)

---

## Day 1 — Problem Definition & Setup

**Objective:** Define scope, set up environment, create folder structure.

**Steps:**
1. Created project directory: `stock_analyzer/`
2. Initialised virtual environment: `python -m venv venv && source venv/bin/activate`
3. Installed dependencies: `pip install pandas numpy matplotlib pytest`
4. Created `requirements.txt`
5. Planned modules: loader → indicators → analysis → visualizer → CLI

**Outcome:** Working environment, clear module plan.

---

## Day 2 — Dataset Generation

**Objective:** Create realistic synthetic OHLCV data without needing paid APIs.

**Steps:**
1. Studied OHLCV format: Open, High, Low, Close, Volume
2. Implemented Geometric Brownian Motion (GBM) for price simulation
3. Added per-symbol volatility and trend parameters
4. Skipped weekends (no trading days)
5. Generated 1305 rows for 5 symbols across 2023

**Key concept:** GBM formula — `price *= (1 + trend + vol * random_shock)`

**Outcome:** `data/stocks.csv` with 1305 rows

---

## Day 3 — Data Loader Module

**Objective:** Build robust CSV loading with validation.

**Steps:**
1. Used `pd.read_csv()` with `parse_dates=["Date"]`
2. Added required-column validation
3. Implemented `get_symbol()` helper with error messages
4. Added assertions: `High >= Low`, `Volume > 0`
5. Sorted by Symbol + Date for consistent processing

**Outcome:** `src/loader.py` — tested manually

---

## Day 4-5 — Technical Indicators

**Objective:** Implement 5 industry-standard indicators.

**SMA (Simple Moving Average):**
- Formula: `sum(close[i-n:i]) / n`
- Implementation: `close.rolling(window).mean()`

**EMA (Exponential Moving Average):**
- Gives more weight to recent prices
- Implementation: `close.ewm(span=window, adjust=False).mean()`

**RSI (Relative Strength Index):**
- Measures momentum; range 0–100
- Uses Wilder's smoothing: `RS = avg_gain / avg_loss`
- Formula: `RSI = 100 - (100 / (1 + RS))`

**MACD:**
- MACD line = EMA(12) − EMA(26)
- Signal line = EMA(9) of MACD line
- Histogram = MACD − Signal

**Bollinger Bands:**
- Middle = SMA(20)
- Upper = Middle + 2σ, Lower = Middle − 2σ

**Outcome:** `src/indicators.py` — all indicators verified manually

---

## Day 6 — Analysis Module

**Objective:** Portfolio-level metrics and signal generation.

**Metrics implemented:**
- Total return: `(end - start) / start * 100`
- Annualised return: `(1 + mean_daily_return)^252 - 1`
- Annualised volatility: `std(returns) * sqrt(252)`
- Sharpe ratio: `ann_return / ann_volatility`
- Max drawdown: `min((cumulative - rolling_max) / rolling_max)`

**Signal strategies:**
- SMA Crossover: SMA20 > SMA50 and was below yesterday → BUY
- RSI: < 30 → BUY (oversold), > 70 → SELL (overbought)

**Outcome:** `src/analysis.py`

---

## Day 7-8 — Visualizer

**Objective:** Create 6 publication-quality charts.

**Chart types built:**
1. Price + Moving Averages + Bollinger Bands + Volume
2. RSI with overbought/oversold zones
3. MACD + Signal + Histogram
4. Price with BUY/SELL signal markers
5. Correlation heatmap (all symbols)
6. Normalised performance comparison

**Design decisions:**
- Dark theme (`#0F172A` background) for finance aesthetic
- Green/red for BUY/SELL markers
- All charts save to `outputs/` folder

**Outcome:** `src/visualizer.py` + 22 PNG charts generated

---

## Day 9 — CLI (main.py)

**Objective:** User-friendly command-line interface.

**Commands implemented:**
```bash
python main.py                    # Full run
python main.py --symbol AAPL      # Single symbol
python main.py --compare          # Compare all
python main.py --report           # Export CSV
python main.py --plot rsi         # Specific chart only
```

**Outcome:** `main.py` with argparse

---

## Day 10 — Unit Testing

**Objective:** Write 25 tests covering all modules.

**Test groups:**
- `TestSMA` — 4 tests (type, NaN behavior, value correctness, name)
- `TestEMA` — 3 tests
- `TestRSI` — 3 tests (range, oversold detection)
- `TestMACD` — 3 tests (columns, histogram = MACD - Signal)
- `TestBollingerBands` — 2 tests (columns, upper >= lower)
- `TestSummaryStats` — 2 tests
- `TestSignals` — 2 tests (valid values, labels)
- `TestCorrelation` — 3 tests (shape, diagonal, symmetry)
- `TestLoader` — 3 tests (load, columns, error handling)

**Result:** 25/25 passing ✅

---

## Day 11 — Documentation & README

- Wrote GitHub-ready README with badges, usage, sample output
- Completed this logbook
- Created architecture diagram

---

## Day 12 — Demo & Polish

**Demo script:**
```bash
python data/generate_data.py
python main.py --compare
python main.py --symbol AAPL
python main.py --report
pytest tests/ -v
```

**Screenshots to capture:**
1. Terminal output of `python main.py --compare`
2. `outputs/AAPL_price_ma.png`
3. `outputs/AAPL_signals.png`
4. `outputs/correlation_heatmap.png`
5. `pytest` output showing 25 passed

---

## Key Learnings

| Topic | What was learned |
|-------|-----------------|
| Pandas rolling/ewm | How to compute time-series indicators efficiently |
| NumPy vectorisation | Avoid Python loops for financial calculations |
| Matplotlib GridSpec | Multi-panel financial charts |
| pytest fixtures | Reusable test data across test classes |
| GBM simulation | How to model realistic price paths |
| Sharpe ratio | Risk-adjusted return measurement |
| Max drawdown | Worst peak-to-trough loss calculation |
