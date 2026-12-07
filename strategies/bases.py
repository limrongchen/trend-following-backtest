"""The two base strategies that strategies 5 and 6 are built on, plus shared helpers.
Both bases use one price table that also has SPY and IEF, so a 60/40 core can be added."""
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
EVENTS = {"2008 crash": ("2008-08-29", "2009-03-09"), "2009 rebound": ("2009-03-09", "2009-12-31"),
          "COVID crash": ("2020-02-19", "2020-03-23"), "COVID rebound": ("2020-03-23", "2020-08-31"),
          "2022 inflation year": ("2021-12-31", "2022-12-30"), "2023 rally": ("2022-12-30", "2023-12-29")}

prices, sectors, hedge, month_starts = load_data()
BIL = prices["BIL"].pct_change()


def bases():
    """name -> (price table, monthly weights). Sector pool gets SPY added so a 60/40 core is possible."""
    sector_pool = hedge.join(prices[["SPY"]], how="inner")
    dm = momentum_weights(prices, TOP_N, month_starts).reindex(columns=prices.columns, fill_value=0.0)
    sec = momentum_weights(hedge, SECTOR_HEDGE_TOP_N, month_starts).reindex(columns=sector_pool.columns, fill_value=0.0)
    return {"Dual momentum": (prices, dm), "Sector rotation": (sector_pool, sec)}


def run(pool, w, a, b=None):
    w = w.loc[a:b]
    return run_backtest(pool.loc[w.index[0]:b], w, cost=COST)


def stats(eq):
    r = daily_returns(eq).dropna()
    return {"Sharpe": round(sharpe(r, BIL), 2), "CAGR %": round(cagr(eq) * 100, 1),
            "Vol %": round(volatility(r) * 100, 1), "MaxDD %": round(max_drawdown(eq) * 100, 1)}


def event_returns(eq):
    return {e: round((eq.asof(pd.Timestamp(b)) / eq.asof(pd.Timestamp(a)) - 1) * 100, 1) for e, (a, b) in EVENTS.items()}


def is_useful(train_new, train_base, test_new, test_base):
    """Useful = higher Sharpe in BOTH periods, or smaller drawdown in both without a lower Sharpe."""
    sharpe_both = train_new["Sharpe"] > train_base["Sharpe"] and test_new["Sharpe"] > test_base["Sharpe"]
    dd_both = all(n["MaxDD %"] > b["MaxDD %"] and n["Sharpe"] >= b["Sharpe"]
                  for n, b in ((train_new, train_base), (test_new, test_base)))
    return "YES" if (sharpe_both or dd_both) else "no"
