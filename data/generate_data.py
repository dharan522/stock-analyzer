"""
generate_data.py — Creates synthetic OHLCV stock data for 5 companies.
Run once: python data/generate_data.py
"""
import csv
import random
import math
from datetime import date, timedelta

STOCKS = {
    "AAPL": {"start": 150.0, "volatility": 0.015, "trend": 0.0004},
    "GOOGL": {"start": 2800.0, "volatility": 0.018, "trend": 0.0003},
    "TSLA": {"start": 200.0, "volatility": 0.030, "trend": 0.0002},
    "MSFT": {"start": 310.0, "volatility": 0.012, "trend": 0.0005},
    "AMZN": {"start": 3400.0, "volatility": 0.020, "trend": 0.0003},
}

def generate_ohlcv(symbol, params, days=365):
    rows = []
    price = params["start"]
    start_date = date(2023, 1, 2)
    vol = params["volatility"]
    trend = params["trend"]

    for i in range(days):
        current_date = start_date + timedelta(days=i)
        if current_date.weekday() >= 5:
            continue

        # Geometric Brownian Motion
        change = trend + vol * (2 * random.random() - 1)
        price *= (1 + change)

        high = price * (1 + abs(random.gauss(0, vol / 2)))
        low  = price * (1 - abs(random.gauss(0, vol / 2)))
        open_price = price * (1 + random.gauss(0, vol / 4))
        volume = int(random.gauss(10_000_000, 2_000_000))

        rows.append({
            "Date":   current_date.isoformat(),
            "Symbol": symbol,
            "Open":   round(open_price, 2),
            "High":   round(high, 2),
            "Low":    round(low, 2),
            "Close":  round(price, 2),
            "Volume": max(volume, 1_000_000),
        })
    return rows

if __name__ == "__main__":
    import os
    out = os.path.join(os.path.dirname(__file__), "stocks.csv")
    fieldnames = ["Date","Symbol","Open","High","Low","Close","Volume"]
    all_rows = []
    for sym, params in STOCKS.items():
        all_rows.extend(generate_ohlcv(sym, params))

    all_rows.sort(key=lambda r: (r["Date"], r["Symbol"]))

    with open(out, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_rows)

    print(f"✅ Generated {len(all_rows)} rows → {out}")
