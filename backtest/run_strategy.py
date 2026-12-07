import sys
from pathlib import Path
import pandas as pd

sys.path.append(str(Path(__file__).resolve().parent.parent))   # so we can import signals/ and portfolio/
from metrics import daily_returns, cagr, sharpe, max_drawdown
from engine import run_backtest
from signals.momentum import momentum
from portfolio.dual_momentum import dual_momentum_weights, to_trade_dates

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





TRAIN_START = "2008-06-02"   # first month where even a 12m lookback has a signal
TRAIN_END   = "2018-12-31"   # 2019+ = TEST period -> do NOT look while choosing
LOOKBACKS = [1, 3, 6, 9, 12]
TOP_NS    = [1, 2, 3, 4]

prices = pd.read_csv("data/prices.csv", index_col=0, parse_dates=True).loc["2007-05-30":]
month_starts = prices.groupby(prices.index.to_period("M")).head(1).index
train = prices.loc[TRAIN_START:TRAIN_END]

results = []
for lb in LOOKBACKS:
    mom = momentum(prices, lb)
    for n in TOP_NS:
        w = to_trade_dates(dual_momentum_weights(mom, n), month_starts)
        w = w.loc[TRAIN_START:TRAIN_END]
        equity = run_backtest(train, w)
        r = daily_returns(equity).dropna()
        results.append({"lookback": lb, "top_n": n,
                        "sharpe": sharpe(r), "cagr": cagr(equity), "max_dd": max_drawdown(equity)})

df = pd.DataFrame(results)
for col in ["sharpe", "cagr", "max_dd"]:
    print(f"\n{col.upper()}   (rows = lookback months, columns = top N)")
    print(df.pivot(index="lookback", columns="top_n", values=col).round(2))

# benchmark on the SAME training period
ms = month_starts[(month_starts >= TRAIN_START) & (month_starts <= TRAIN_END)]
eq = run_backtest(train[["SPY", "IEF"]], pd.DataFrame({"SPY": 0.6, "IEF": 0.4}, index=ms))
r = daily_returns(eq).dropna()
print(f"\n60/40 on training period: Sharpe {sharpe(r):.2f} | CAGR {cagr(eq):.2%} | MaxDD {max_drawdown(eq):.2%}")