"""
src/visualizer.py — Chart generation using matplotlib.
Saves all charts to outputs/ directory.
"""
import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.gridspec import GridSpec

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "outputs")

PALETTE = {
    "price": "#2563EB", "sma20": "#F59E0B", "sma50": "#10B981",
    "ema20": "#8B5CF6", "bb_upper": "#94A3B8", "bb_lower": "#94A3B8",
    "bb_fill": "#E2E8F0", "macd": "#3B82F6", "signal": "#EF4444",
    "hist_pos": "#10B981", "hist_neg": "#EF4444",
    "rsi": "#8B5CF6", "buy": "#10B981", "sell": "#EF4444",
    "volume": "#CBD5E1", "bg": "#0F172A", "axes_bg": "#1E293B",
    "grid": "#334155", "text": "#E2E8F0", "subtext": "#94A3B8",
}

def _style_ax(ax):
    ax.set_facecolor(PALETTE["axes_bg"])
    ax.tick_params(colors=PALETTE["subtext"], labelsize=8)
    for spine in ax.spines.values():
        spine.set_color(PALETTE["grid"])
    ax.yaxis.label.set_color(PALETTE["subtext"])
    ax.xaxis.label.set_color(PALETTE["subtext"])
    ax.grid(True, color=PALETTE["grid"], linewidth=0.4, linestyle="--", alpha=0.6)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b '%y"))
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
    plt.setp(ax.xaxis.get_majorticklabels(), rotation=30, ha="right")

def _save(fig, filename):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    path = os.path.join(OUTPUT_DIR, filename)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor=PALETTE["bg"])
    plt.close(fig)
    print(f"  Saved -> outputs/{filename}")
    return path

def plot_price_ma(df, symbol):
    from src.indicators import add_all_indicators
    d = add_all_indicators(df.copy())
    fig = plt.figure(figsize=(14, 8))
    fig.patch.set_facecolor(PALETTE["bg"])
    gs = GridSpec(2, 1, figure=fig, height_ratios=[4, 1], hspace=0.05)
    ax1 = fig.add_subplot(gs[0])
    ax2 = fig.add_subplot(gs[1], sharex=ax1)

    ax1.fill_between(d["Date"], d["BB_Upper"], d["BB_Lower"],
                     color=PALETTE["bb_fill"], alpha=0.1, label="Bollinger Bands")
    ax1.plot(d["Date"], d["BB_Upper"], color=PALETTE["bb_upper"], lw=0.6, ls="--")
    ax1.plot(d["Date"], d["BB_Lower"], color=PALETTE["bb_lower"], lw=0.6, ls="--")
    ax1.plot(d["Date"], d["Close"],  color=PALETTE["price"], lw=1.4, label="Close", zorder=3)
    ax1.plot(d["Date"], d["SMA_20"], color=PALETTE["sma20"],  lw=1.0, label="SMA 20")
    ax1.plot(d["Date"], d["SMA_50"], color=PALETTE["sma50"],  lw=1.0, label="SMA 50")
    ax1.plot(d["Date"], d["EMA_20"], color=PALETTE["ema20"],  lw=0.8, ls=":", label="EMA 20")
    ax1.set_title(f"{symbol} — Price & Moving Averages", color=PALETTE["text"], fontsize=13, pad=10)
    ax1.set_ylabel("Price (USD)", color=PALETTE["subtext"])
    ax1.legend(facecolor=PALETTE["axes_bg"], edgecolor=PALETTE["grid"],
               labelcolor=PALETTE["text"], fontsize=8, loc="upper left")
    _style_ax(ax1)
    plt.setp(ax1.xaxis.get_majorticklabels(), visible=False)

    colors = [PALETTE["buy"] if d["Close"].iloc[i] >= d["Open"].iloc[i]
              else PALETTE["sell"] for i in range(len(d))]
    ax2.bar(d["Date"], d["Volume"], color=colors, alpha=0.7, width=0.8)
    ax2.set_ylabel("Volume", color=PALETTE["subtext"], fontsize=8)
    _style_ax(ax2)
    return _save(fig, f"{symbol}_price_ma.png")

def plot_rsi(df, symbol):
    from src.indicators import rsi
    r = rsi(df["Close"])
    fig, ax = plt.subplots(figsize=(14, 4))
    fig.patch.set_facecolor(PALETTE["bg"])
    ax.plot(df["Date"], r, color=PALETTE["rsi"], lw=1.2, label="RSI(14)")
    ax.axhline(70, color=PALETTE["sell"], ls="--", lw=0.8, label="Overbought (70)")
    ax.axhline(30, color=PALETTE["buy"],  ls="--", lw=0.8, label="Oversold (30)")
    ax.fill_between(df["Date"], r, 70, where=(r >= 70), color=PALETTE["sell"], alpha=0.15)
    ax.fill_between(df["Date"], r, 30, where=(r <= 30), color=PALETTE["buy"],  alpha=0.15)
    ax.set_ylim(0, 100)
    ax.set_title(f"{symbol} — RSI (14)", color=PALETTE["text"], fontsize=12, pad=8)
    ax.set_ylabel("RSI", color=PALETTE["subtext"])
    ax.legend(facecolor=PALETTE["axes_bg"], edgecolor=PALETTE["grid"],
              labelcolor=PALETTE["text"], fontsize=8)
    _style_ax(ax)
    return _save(fig, f"{symbol}_rsi.png")

def plot_macd(df, symbol):
    from src.indicators import macd
    m = macd(df["Close"])
    fig = plt.figure(figsize=(14, 6))
    fig.patch.set_facecolor(PALETTE["bg"])
    gs = GridSpec(2, 1, figure=fig, height_ratios=[1, 1], hspace=0.05)
    ax1 = fig.add_subplot(gs[0])
    ax2 = fig.add_subplot(gs[1], sharex=ax1)
    ax1.plot(df["Date"], m["MACD"],   color=PALETTE["macd"],   lw=1.2, label="MACD")
    ax1.plot(df["Date"], m["Signal"], color=PALETTE["signal"], lw=1.0, ls="--", label="Signal")
    ax1.axhline(0, color=PALETTE["grid"], lw=0.5)
    ax1.set_title(f"{symbol} — MACD", color=PALETTE["text"], fontsize=12, pad=8)
    ax1.legend(facecolor=PALETTE["axes_bg"], edgecolor=PALETTE["grid"],
               labelcolor=PALETTE["text"], fontsize=8)
    _style_ax(ax1)
    plt.setp(ax1.xaxis.get_majorticklabels(), visible=False)
    pos = m["Histogram"] >= 0
    ax2.bar(df["Date"][pos],  m["Histogram"][pos],  color=PALETTE["hist_pos"], alpha=0.8, width=0.8)
    ax2.bar(df["Date"][~pos], m["Histogram"][~pos], color=PALETTE["hist_neg"], alpha=0.8, width=0.8)
    ax2.axhline(0, color=PALETTE["grid"], lw=0.5)
    ax2.set_ylabel("Histogram", color=PALETTE["subtext"], fontsize=8)
    _style_ax(ax2)
    return _save(fig, f"{symbol}_macd.png")

def plot_signals(df, symbol):
    from src.analysis import generate_signals
    d = generate_signals(df.copy())
    fig, ax = plt.subplots(figsize=(14, 5))
    fig.patch.set_facecolor(PALETTE["bg"])
    ax.plot(d["Date"], d["Close"], color=PALETTE["price"], lw=1.2, label="Close", zorder=2)
    ax.plot(d["Date"], d["SMA_20"], color=PALETTE["sma20"], lw=0.8, ls="--", label="SMA 20")
    ax.plot(d["Date"], d["SMA_50"], color=PALETTE["sma50"], lw=0.8, ls="--", label="SMA 50")
    buys  = d[d["Signal"] == 1]
    sells = d[d["Signal"] == -1]
    ax.scatter(buys["Date"],  buys["Close"],  marker="^", color=PALETTE["buy"],  s=80, zorder=5, label=f"BUY ({len(buys)})")
    ax.scatter(sells["Date"], sells["Close"], marker="v", color=PALETTE["sell"], s=80, zorder=5, label=f"SELL ({len(sells)})")
    ax.set_title(f"{symbol} — SMA Crossover Signals", color=PALETTE["text"], fontsize=12, pad=8)
    ax.set_ylabel("Price (USD)", color=PALETTE["subtext"])
    ax.legend(facecolor=PALETTE["axes_bg"], edgecolor=PALETTE["grid"],
              labelcolor=PALETTE["text"], fontsize=8)
    _style_ax(ax)
    return _save(fig, f"{symbol}_signals.png")

def plot_correlation(df):
    from src.analysis import correlation_matrix
    corr = correlation_matrix(df)
    symbols = corr.columns.tolist()
    n = len(symbols)
    fig, ax = plt.subplots(figsize=(7, 6))
    fig.patch.set_facecolor(PALETTE["bg"])
    ax.set_facecolor(PALETTE["axes_bg"])
    cmap = matplotlib.colormaps.get_cmap("RdYlGn")
    for i, r in enumerate(symbols):
        for j, c in enumerate(symbols):
            val = corr.loc[r, c]
            color = cmap((val + 1) / 2)
            ax.add_patch(plt.Rectangle((j, n - i - 1), 1, 1, color=color))
            ax.text(j + 0.5, n - i - 0.5, f"{val:.2f}",
                    ha="center", va="center", fontsize=10,
                    color="black" if 0.3 < (val + 1) / 2 < 0.7 else "white",
                    fontweight="bold")
    ax.set_xlim(0, n); ax.set_ylim(0, n)
    ax.set_xticks([i + 0.5 for i in range(n)])
    ax.set_yticks([i + 0.5 for i in range(n)])
    ax.set_xticklabels(symbols, color=PALETTE["text"], fontsize=10)
    ax.set_yticklabels(list(reversed(symbols)), color=PALETTE["text"], fontsize=10)
    ax.set_title("Return Correlation Matrix", color=PALETTE["text"], fontsize=12, pad=8)
    for spine in ax.spines.values():
        spine.set_color(PALETTE["grid"])
    return _save(fig, "correlation_heatmap.png")

def plot_performance_comparison(df):
    pivoted = df.pivot(index="Date", columns="Symbol", values="Close")
    normalised = pivoted / pivoted.iloc[0] * 100
    colors = ["#2563EB","#F59E0B","#10B981","#EF4444","#8B5CF6"]
    fig, ax = plt.subplots(figsize=(14, 5))
    fig.patch.set_facecolor(PALETTE["bg"])
    for i, col in enumerate(normalised.columns):
        ax.plot(normalised.index, normalised[col], label=col, color=colors[i % len(colors)], lw=1.3)
    ax.axhline(100, color=PALETTE["grid"], ls="--", lw=0.7, label="Baseline")
    ax.set_title("Normalised Price Performance (Base = 100)", color=PALETTE["text"], fontsize=12, pad=8)
    ax.set_ylabel("Normalised Price", color=PALETTE["subtext"])
    ax.legend(facecolor=PALETTE["axes_bg"], edgecolor=PALETTE["grid"],
              labelcolor=PALETTE["text"], fontsize=9)
    _style_ax(ax)
    return _save(fig, "performance_comparison.png")
