import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT))
sys.path.append(str(ROOT / "backtest"))
from config import LOOKBACKS, TOP_N, TEST_START, COST, MA_MONTHS, MA_METHOD
from metrics import report
from engine import run_backtest
from trade_dates import to_trade_dates
from strategies.dual_momentum.dual_momentum import dual_momentum_weights, blended_momentum
from strategies.ma_filter.moving_average import above_moving_average
from strategies.ma_filter.ma_filter import ma_filter_weights

prices = pd.read_csv(ROOT / "data/prices.csv", index_col=0, parse_dates=True).loc["2007-05-30":]
month_starts = prices.groupby(prices.index.to_period("M")).head(1).index

# weights for both locked strategies
w_ma = to_trade_dates(ma_filter_weights(above_moving_average(prices, MA_MONTHS), method=MA_METHOD), month_starts)
w_dm = to_trade_dates(dual_momentum_weights(blended_momentum(prices, LOOKBACKS), TOP_N), month_starts)


def compare(title, start):
    p = prices.loc[start:]
    first = p.index[0]
    ms = month_starts[month_starts >= first]
    bil = p["BIL"].pct_change()
    print(f"\n{title}  (from {first.date()}, {COST:.1%} cost, Sharpe over cash)")
    report("MA filter", run_backtest(p, w_ma.loc[start:], cost=COST), bil)
    report("DualMom",   run_backtest(p, w_dm.loc[start:], cost=COST), bil)
    report("SPY",       run_backtest(p[["SPY"]], pd.DataFrame({"SPY": 1.0}, index=ms)), bil)
    report("60/40",     run_backtest(p[["SPY", "IEF"]], pd.DataFrame({"SPY": 0.6, "IEF": 0.4}, index=ms)), bil)


compare("OUT-OF-SAMPLE TEST (run once!)", TEST_START)
