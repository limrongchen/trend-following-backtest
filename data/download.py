# download daily prices from yahoo finance
# run from the project folder: python3 data/download.py
import sys
from pathlib import Path

import time

import pandas as pd
import yfinance as yf

# so this file can find config.py one folder up
sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import (TICKERS, START_DATE, DATA_END, DATA_FILE, SECTOR_TICKERS, SECTOR_DATA_FILE, DAA_TICKERS, DAA_DATA_FILE,
                    HAA_TICKERS, HAA_DATA_FILE, HEDGE2_TICKERS, HEDGE2_DATA_FILE)


def download_prices(tickers, tries=3, pause=3):
    # one ticker at a time with a pause in between, yahoo blocked me when I
    # downloaded everything at once. if a ticker comes back empty, wait and retry
    columns = {}
    for t in tickers:
        for attempt in range(1, tries + 1):
            # auto_adjust=True adjusts for dividends and splits (复权),
            # so the % change is the real total return
            raw = yf.download(t, start=START_DATE, auto_adjust=True, progress=False)
            close = raw["Close"].squeeze() if not raw.empty else pd.Series(dtype=float)
            if close.notna().any():
                columns[t] = close
                print(f"  {t}: ok")
                break
            print(f"  {t}: no data (attempt {attempt}), waiting {pause * 5} seconds...")
            time.sleep(pause * 5)
        time.sleep(pause)
    return pd.DataFrame(columns).sort_index().loc[:DATA_END]      # same end date for everything


def report(prices, tickers):
    print(f"Rows (trading days): {len(prices)}")
    print("\nFirst date with data for each ETF:")
    for t in prices.columns:
        first = prices[t].first_valid_index()
        print(f"  {t}: {first.date()}  ({tickers[t]})")
    print(f"\nLast date: {prices.index[-1].date()}")


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    universes = [
        ("Main pool", TICKERS, DATA_FILE),
        ("Hedge candidates (strategy 5 search)", HEDGE2_TICKERS, HEDGE2_DATA_FILE),
        ("Sector ETFs", SECTOR_TICKERS, SECTOR_DATA_FILE),
        ("DAA", DAA_TICKERS, DAA_DATA_FILE),
        ("TIP and friends (for the DAA canary test)", HAA_TICKERS, HAA_DATA_FILE),
    ]
    force = "--force" in sys.argv    # add --force to download everything again
    for name, tickers, file in universes:
        print(f"\n===== {name} =====")
        if (root / file).exists() and not force:
            print(f"{file} already exists, skipping (use --force to download again)")
            continue
        prices = download_prices(tickers)
        missing = [t for t in tickers if t not in prices.columns]
        if missing:
            print(f"still no data for {missing}, not saving {file} (old file stays)")
            print("wait a few minutes and try again")
            continue
        report(prices, tickers)
        prices.to_csv(root / file)
        print(f"Saved to {file}")
