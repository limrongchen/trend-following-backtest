# download the long-history candidates in config.LONG_CANDIDATES (from 1985) and show how far back each goes
# run from the project folder: python3 data/download_long.py
import sys
import time
from pathlib import Path
import pandas as pd
import yfinance as yf

ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT))
from config import LONG_CANDIDATES, LONG_DATA_FILE, DATA_END

tickers = [t for group in LONG_CANDIDATES.values() for t in group]
columns = {}
for t in tickers:
    for attempt in range(3):
        raw = yf.download(t, start="1985-01-01", end=(pd.Timestamp(DATA_END) + pd.Timedelta(days=1)).strftime("%Y-%m-%d"), auto_adjust=True, progress=False)
        close = raw["Close"].squeeze() if not raw.empty else pd.Series(dtype=float)
        if close.notna().any():
            columns[t] = close
            break
        time.sleep(10)
    print(f"  {t}: {'first day ' + str(columns[t].first_valid_index().date()) if t in columns else 'NO DATA'}")
    time.sleep(3)

prices = pd.DataFrame(columns).sort_index()
prices.to_csv(ROOT / LONG_DATA_FILE)
print(f"Saved {LONG_DATA_FILE} ({len(prices.columns)} of {len(tickers)} tickers)")
