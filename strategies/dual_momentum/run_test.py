import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]                 # the project folder
sys.path.append(str(ROOT))
sys.path.append(str(ROOT / "backtest"))
from config import LOOKBACKS, TOP_N, TEST_START
from metrics import report
from engine import run_backtest
from trade_dates import to_trade_dates
from strategies.dual_momentum.dual_momentum import dual_momentum_weights, blended_momentum

prices = pd.read_csv("data/prices.csv", index_col=0, parse_dates=True).loc["2007-05-30":]
month_starts = prices.groupby(prices.index.to_period("M")).head(1).index

# the locked strategy's weights for every month
mom = blended_momentum(prices, LOOKBACKS)
w_all = to_trade_dates(dual_momentum_weights(mom, TOP_N), month_starts)


def compare(title, start):
    w = w_all.loc[start:]
    first = w.index[0]
    p = prices.loc[first:]
    ms = month_starts[month_starts >= first]
    bil = p["BIL"].pct_change()     # daily cash return
    print(f"\n{title}  (from {first.date()})")
    for c in [0.0, 0.001, 0.002]:
        report(f"DualMom {c:.1%}", run_backtest(p, w, cost=c),bil)
    report("SPY",   run_backtest(p[["SPY"]], pd.DataFrame({"SPY": 1.0}, index=ms)), bil)
    report("60/40", run_backtest(p[["SPY", "IEF"]], pd.DataFrame({"SPY": 0.6, "IEF": 0.4}, index=ms)), bil)


compare("OUT-OF-SAMPLE TEST (run once!)", TEST_START)
compare("FULL PERIOD", "2008-06-02")