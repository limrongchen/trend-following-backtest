"""Shared helpers for the sector rotation experiment (v1 and v2)."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]          # the project folder
sys.path.append(str(ROOT))
sys.path.append(str(ROOT / "backtest"))
from config import DATA_FILE, SECTOR_DATA_FILE, SECTOR_HEDGE_ASSETS, LOOKBACKS
from trade_dates import to_trade_dates
from strategies.dual_momentum.dual_momentum import dual_momentum_weights, blended_momentum   # reuse strategy 1

TRAIN_START = "2008-06-02"   # same training period as strategies 1 and 2
TRAIN_END   = "2018-12-31"   # 2019+ = test period


def load_data():
    """Return (main pool, sector pool, sector+hedge pool, month_starts), all from BIL's first date."""
    prices  = pd.read_csv(ROOT / DATA_FILE, index_col=0, parse_dates=True).loc["2007-05-30":]
    sectors = pd.read_csv(ROOT / SECTOR_DATA_FILE, index_col=0, parse_dates=True).loc["2007-05-30":]
    hedge   = sectors.drop(columns="BIL").join(prices[SECTOR_HEDGE_ASSETS + ["BIL"]], how="inner")
    month_starts = prices.groupby(prices.index.to_period("M")).head(1).index
    return prices, sectors, hedge, month_starts


def momentum_weights(pool, top_n, month_starts):
    """Dual momentum weights (blend of LOOKBACKS), moved to the next month's first trading day."""
    return to_trade_dates(dual_momentum_weights(blended_momentum(pool, LOOKBACKS), top_n), month_starts)


def holdings(weights, dates):
    """Print what is held on each rebalance date in `dates` (e.g. "2022" or "2022-12":"2024-01")."""
    for d, row in weights.loc[dates].iterrows():
        print(d.date(), " | ".join(f"{k} {v:.0%}" for k, v in row.items() if v > 0))


def sharpe_se(sr, years):
    """Standard error of a Sharpe ratio (Lo, 2002): sqrt((1 + 0.5*SR^2) / years)."""
    return np.sqrt((1 + 0.5 * sr ** 2) / years)
