"""Step 1 of the pipeline: download daily prices for the asset pool.

Run from the project folder:  python3 data/download.py
"""
import sys
from pathlib import Path

import pandas as pd
import yfinance as yf

# Let this script import config.py from the project folder above it
sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import TICKERS, START_DATE, DATA_FILE


def download_prices() -> pd.DataFrame:
    # auto_adjust=True -> prices are adjusted (复权) for dividends and splits,
    # so a % change in price = the TOTAL return an investor really got.
    raw = yf.download(
        list(TICKERS), start=START_DATE, auto_adjust=True, progress=False
    )
    prices = raw["Close"]          # one column per ticker, one row per trading day
    return prices.sort_index()


def report(prices: pd.DataFrame) -> None:
    print(f"Rows (trading days): {len(prices)}")
    print("\nFirst date with data for each ETF:")
    for t in prices.columns:
        first = prices[t].first_valid_index()
        print(f"  {t}: {first.date()}  ({TICKERS[t]})")
    print(f"\nLast date: {prices.index[-1].date()}")


if __name__ == "__main__":
    prices = download_prices()
    report(prices)
    out = Path(__file__).resolve().parent.parent / DATA_FILE
    prices.to_csv(out)
    print(f"\nSaved to {out}")
