import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]                 # the project folder
sys.path.append(str(ROOT))
sys.path.append(str(ROOT / "backtest"))
from metrics import report
from engine import run_backtest
from strategies.dual_momentum.momentum import momentum
from trade_dates import to_trade_dates
from strategies.dual_momentum.dual_momentum import dual_momentum_weights

# test the 60/40 and the dual momentum startegy return and cfag
LOOKBACK = 12   # months
TOP_N = 3

prices = pd.read_csv("data/prices.csv", index_col=0, parse_dates=True).loc["2007-05-30":]
month_starts = prices.groupby(prices.index.to_period("M")).head(1).index

# 1. signal at each month-end
mom = momentum(prices, LOOKBACK)
w = dual_momentum_weights(mom, TOP_N)

# 2. NO LOOK-AHEAD: a signal from month-end m is traded on the first day of month m+1
w.index = w.index.to_period("M") + 1
starts = pd.Series(month_starts, index=month_starts.to_period("M"))
w = w[w.index.isin(starts.index)]
w.index = pd.DatetimeIndex(starts[w.index].values)
w = w[w.sum(axis=1) > 0]          # drop months before the signal exists

# 3. run all three from the SAME start date (fair comparison)
start = w.index[0]
p = prices.loc[start:]
ms = month_starts[month_starts >= start]

print(f"Backtest from {start.date()}  (lookback {LOOKBACK}m, top {TOP_N})")
report("DualMom", run_backtest(p, w))
report("SPY",     run_backtest(p[["SPY"]], pd.DataFrame({"SPY": 1.0}, index=ms)))
report("60/40",   run_backtest(p[["SPY", "IEF"]], pd.DataFrame({"SPY": 0.6, "IEF": 0.4}, index=ms)))
