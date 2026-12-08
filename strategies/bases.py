# the two base strategies that strategy 4 (core + satellite) is built on, plus a few helpers.
# both use a price table that also has SPY and IEF in it, so a 60/40 core can be added on top.
import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT))
sys.path.append(str(ROOT / "backtest"))
from config import COST, TOP_N, SECTOR_HEDGE_TOP_N, TEST_START
from metrics import daily_returns, cagr, volatility, sharpe, max_drawdown
from engine import run_backtest
from strategies.sector_rotation.common import load_data, momentum_weights

TRAIN = ("2008-06-02", "2018-12-31")
TEST = (TEST_START, None)
EVENTS = {
    "2008 crash": ("2008-08-29", "2009-03-09"),
    "2009 rebound": ("2009-03-09", "2009-12-31"),
    "COVID crash": ("2020-02-19", "2020-03-23"),
    "COVID rebound": ("2020-03-23", "2020-08-31"),
    "2022 inflation year": ("2021-12-31", "2022-12-30"),
    "2023 rally": ("2022-12-30", "2023-12-29"),
}

prices, sectors, hedge, month_starts = load_data()
BIL = prices["BIL"].pct_change()


def bases():
    # returns name -> (price table, monthly weights)
    # the sector pool doesn't have SPY, so I add it (needed for the core)
    sector_pool = hedge.join(prices[["SPY"]], how="inner")
    dm = momentum_weights(prices, TOP_N, month_starts)
    dm = dm.reindex(columns=prices.columns, fill_value=0.0)
    sec = momentum_weights(hedge, SECTOR_HEDGE_TOP_N, month_starts)
    sec = sec.reindex(columns=sector_pool.columns, fill_value=0.0)
    return {"Dual momentum": (prices, dm), "Sector rotation": (sector_pool, sec)}


def run(pool, w, start, end=None):
    w = w.loc[start:end]
    return run_backtest(pool.loc[w.index[0]:end], w, cost=COST)


def stats(eq):
    r = daily_returns(eq).dropna()
    return {"Sharpe": round(sharpe(r, BIL), 2),
            "CAGR %": round(cagr(eq) * 100, 1),
            "Vol %": round(volatility(r) * 100, 1),
            "MaxDD %": round(max_drawdown(eq) * 100, 1)}


def event_returns(eq):
    out = {}
    for name, (a, b) in EVENTS.items():
        out[name] = round((eq.asof(pd.Timestamp(b)) / eq.asof(pd.Timestamp(a)) - 1) * 100, 1)
    return out


def is_useful(train_new, train_base, test_new, test_base):
    # useful = higher Sharpe in both periods,
    # or smaller drawdown in both periods without the Sharpe going down
    better_sharpe = train_new["Sharpe"] > train_base["Sharpe"] and test_new["Sharpe"] > test_base["Sharpe"]
    smaller_dd = True
    for new, base in ((train_new, train_base), (test_new, test_base)):
        if not (new["MaxDD %"] > base["MaxDD %"] and new["Sharpe"] >= base["Sharpe"]):
            smaller_dd = False
    if better_sharpe or smaller_dd:
        return "YES"
    return "no"
