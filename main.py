"""
main.py — CLI entry point for the Stock Market Data Analyzer.

Usage examples:
  python main.py                          # full report, all symbols
  python main.py --symbol AAPL            # single symbol deep-dive
  python main.py --symbol TSLA --plot all # all charts for TSLA
  python main.py --compare                # compare all stocks
  python main.py --report                 # export summary CSV
"""
import argparse
import sys
import os

# Allow running from project root
sys.path.insert(0, os.path.dirname(__file__))

from src.loader   import load_data, get_symbol, available_symbols
from src.analysis import summary_stats, compare_symbols, generate_signals, rsi_signals
from src.visualizer import (plot_price_ma, plot_rsi, plot_macd,
                             plot_signals, plot_correlation,
                             plot_performance_comparison)


def print_header(text):
    print("\n" + "═" * 60)
    print(f"  {text}")
    print("═" * 60)


def print_dict(d):
    for k, v in d.items():
        print(f"  {k:<28} {v}")


def run_single(df, symbol, plots):
    print_header(f"Deep-dive: {symbol}")
    sym_df = get_symbol(df, symbol)
    stats = summary_stats(sym_df)
    print_dict(stats)

    # Latest signal
    signals = generate_signals(sym_df)
    last_sig = signals[signals["Signal"] != 0]
    if not last_sig.empty:
        row = last_sig.iloc[-1]
        print(f"\n  Latest signal : {row['Signal_Label']}  on {row['Date'].date()}  @ ${row['Close']:.2f}")

    # RSI status
    rsi_df = rsi_signals(sym_df)
    last_rsi = rsi_df.iloc[-1]
    print(f"  Current RSI   : {last_rsi['RSI']:.1f}  ({last_rsi['RSI_Signal']})")

    # Charts
    if plots in ("all", "price"):
        print("\n  Generating charts...")
        plot_price_ma(sym_df, symbol)
    if plots in ("all", "rsi"):
        plot_rsi(sym_df, symbol)
    if plots in ("all", "macd"):
        plot_macd(sym_df, symbol)
    if plots in ("all", "signals"):
        plot_signals(sym_df, symbol)


def run_compare(df):
    print_header("Multi-Stock Comparison")
    symbols = available_symbols(df)
    comp = compare_symbols(df, symbols)
    print(comp.to_string())
    print()
    plot_performance_comparison(df)
    plot_correlation(df)


def run_report(df):
    import pandas as pd
    print_header("Exporting Summary Report")
    symbols = available_symbols(df)
    comp = compare_symbols(df, symbols)
    os.makedirs("outputs", exist_ok=True)
    path = "outputs/summary_report.csv"
    comp.to_csv(path)
    print(f"  Report saved → {path}")


def main():
    parser = argparse.ArgumentParser(
        description="Stock Market Data Analyzer — Python Project"
    )
    parser.add_argument("--symbol",  type=str, default=None,
                        help="Ticker symbol, e.g. AAPL")
    parser.add_argument("--plot",    type=str, default="all",
                        choices=["all","price","rsi","macd","signals","none"],
                        help="Which charts to generate (default: all)")
    parser.add_argument("--compare", action="store_true",
                        help="Compare all stocks side-by-side")
    parser.add_argument("--report",  action="store_true",
                        help="Export summary CSV report")
    parser.add_argument("--data",    type=str, default=None,
                        help="Path to custom CSV file")
    args = parser.parse_args()

    print("\n  Stock Market Data Analyzer v1.0")
    print("  ─────────────────────────────────")

    try:
        df = load_data(args.data) if args.data else load_data()
    except FileNotFoundError as e:
        print(f"\n  ERROR: {e}")
        sys.exit(1)

    syms = available_symbols(df)
    print(f"  Loaded {len(df)} rows | Symbols: {', '.join(syms)}")

    if args.compare or (not args.symbol and not args.report):
        run_compare(df)

    if args.symbol:
        run_single(df, args.symbol.upper(), args.plot)
    elif not args.compare and not args.report:
        # Default: run full report on all symbols
        for sym in syms:
            run_single(df, sym, args.plot)

    if args.report:
        run_report(df)

    print("\n  Done. Check outputs/ folder for all charts.\n")


if __name__ == "__main__":
    main()
