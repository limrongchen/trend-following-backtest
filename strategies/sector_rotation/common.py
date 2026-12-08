# stuff that v1 and v2 both use
import sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT))
sys.path.append(str(ROOT / "backtest"))
from config import DATA_FILE, SECTOR_DATA_FILE, SECTOR_HEDGE_ASSETS, LOOKBACKS
from trade_dates import to_trade_dates
from strategies.dual_momentum.dual_momentum import dual_momentum_weights, blended_momentum

TRAIN_START = "2008-06-02"   # same split as strategies 1 and 2
TRAIN_END = "2018-12-31"


def load_data():
    # main pool, sectors, sectors + bonds/gold, and the first trading day of each month
    prices = pd.read_csv(ROOT / DATA_FILE, index_col=0, parse_dates=True).loc["2007-05-30":]
    sectors = pd.read_csv(ROOT / SECTOR_DATA_FILE, index_col=0, parse_dates=True).loc["2007-05-30":]
    hedge = sectors.drop(columns="BIL").join(prices[SECTOR_HEDGE_ASSETS + ["BIL"]], how="inner")
    month_starts = prices.groupby(prices.index.to_period("M")).head(1).index
    return prices, sectors, hedge, month_starts


def momentum_weights(pool, top_n, month_starts):
    # same rules as dual momentum, just on a different pool
    mom = blended_momentum(pool, LOOKBACKS)
    return to_trade_dates(dual_momentum_weights(mom, top_n), month_starts)


def holdings(weights, dates):
    # print what we held on each rebalance day, e.g. holdings(w, "2022")
    for d, row in weights.loc[dates].iterrows():
        held = [f"{k} {v:.0%}" for k, v in row.items() if v > 0]
        print(d.date(), " | ".join(held))


def sharpe_se(sr, years):
    # standard error of a Sharpe ratio (Lo 2002)
    return np.sqrt((1 + 0.5 * sr ** 2) / years)
