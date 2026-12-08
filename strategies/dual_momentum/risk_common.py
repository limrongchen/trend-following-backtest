# shared setup for the 1B scripts
import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT))
sys.path.append(str(ROOT / "backtest"))
from config import COST, DATA_FILE, TOP_N, LOOKBACKS, TEST_START, RISK_WEIGHT_VOL_DAYS
from metrics import daily_returns, cagr, volatility, sharpe, max_drawdown
from engine import run_backtest
from trade_dates import to_trade_dates
from strategies.dual_momentum.dual_momentum import blended_momentum
from strategies.dual_momentum.risk_weighting import risk_weights, month_end_vol

TRAIN = ("2008-06-02", "2018-12-31")
TEST = (TEST_START, None)
OUT = ROOT / "reports" / "dual_momentum"
prices = pd.read_csv(ROOT / DATA_FILE, index_col=0, parse_dates=True).loc["2007-05-30":]
month_starts = prices.groupby(prices.index.to_period("M")).head(1).index
bil = prices["BIL"].pct_change()
mom = blended_momentum(prices, LOOKBACKS)
vol = month_end_vol(prices, RISK_WEIGHT_VOL_DAYS)


def weights(risk_rank=False, risk_weight=False):
    return to_trade_dates(risk_weights(mom, vol, TOP_N, risk_rank, risk_weight), month_starts)


def run(w, start, end=None, cost=COST, pool=prices):
    w = w.loc[start:end]
    return run_backtest(pool.loc[w.index[0]:end], w, cost=cost)


def stats(eq):
    r = daily_returns(eq).dropna()
    return {"Sharpe": round(sharpe(r, bil), 2), "CAGR %": round(cagr(eq) * 100, 1),
            "Vol %": round(volatility(r) * 100, 1), "MaxDD %": round(max_drawdown(eq) * 100, 1)}
