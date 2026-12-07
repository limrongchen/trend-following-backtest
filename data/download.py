"""Step 1 of the pipeline: download daily prices for the asset pool.

Run from the project folder:  python3 data/download.py
"""
import sys
from pathlib import Path

import time

import pandas as pd
import yfinance as yf

# Let this script import config.py from the project folder above it
sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import (TICKERS, START_DATE, DATA_FILE, SECTOR_TICKERS, SECTOR_DATA_FILE, DAA_TICKERS, DAA_DATA_FILE,
                    HAA_TICKERS, HAA_DATA_FILE)


def download_prices(tickers, tries=3, pause=3) -> pd.DataFrame:
    """Download adjusted daily closes ONE ticker at a time, with a short pause between
    them, because Yahoo blocks us when we ask for too much too fast.
    A ticker that comes back empty is retried after a longer wait."""
    columns = {}
    for t in tickers:
        for attempt in range(1, tries + 1):
            # auto_adjust=True -> prices are adjusted (复权) for dividends and splits,
            # so a % change in price = the TOTAL return an investor really got.
            raw = yf.download(t, start=START_DATE, auto_adjust=True, progress=False)
            close = raw["Close"].squeeze() if not raw.empty else pd.Series(dtype=float)
            if close.notna().any():
                columns[t] = close
                print(f"  {t}: ok")
                break
            print(f"  {t}: no data (attempt {attempt}), waiting {pause * 5} seconds...")
            time.sleep(pause * 5)
        time.sleep(pause)
    return pd.DataFrame(columns).sort_index()


def report(prices: pd.DataFrame, tickers) -> None:
    print(f"Rows (trading days): {len(prices)}")
    print("\nFirst date with data for each ETF:")
    for t in prices.columns:
        first = prices[t].first_valid_index()
        print(f"  {t}: {first.date()}  ({tickers[t]})")
    print(f"\nLast date: {prices.index[-1].date()}")


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    universes = [
        ("Main pool (strategies 1-2)", TICKERS, DATA_FILE),
        ("Sector ETFs (strategy 3)", SECTOR_TICKERS, SECTOR_DATA_FILE),
        ("DAA universe (strategy 4)", DAA_TICKERS, DAA_DATA_FILE),
        ("HAA universe (strategy 4, part 2)", HAA_TICKERS, HAA_DATA_FILE),
    ]
    force = "--force" in sys.argv          # python3 data/download.py --force  -> download everything again
    for name, tickers, file in universes:
        print(f"\n===== {name} =====")
        if (root / file).exists() and not force:
            print(f"{file} already exists, skipping (use --force to download again)")
            continue
        prices = download_prices(tickers)
        missing = [t for t in tickers if t not in prices.columns]
        if missing:
            print(f"Still no data for {missing}. NOT saving {file}, so the old file stays safe.")
            print("Wait a few minutes and run this script again.")
            continue
        report(prices, tickers)
        prices.to_csv(root / file)
        print(f"Saved to {file}")
