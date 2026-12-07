import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]                 # the project folder
sys.path.append(str(ROOT))
sys.path.append(str(ROOT / "backtest"))
from config import COST
from metrics import daily_returns, cagr, sharpe, max_drawdown
from engine import run_backtest
from portfolio.dual_momentum import to_trade_dates
from strategies.ma_filter.moving_average import above_moving_average
from strategies.ma_filter.ma_filter import ma_filter_weights

TRAIN_START = "2008-06-02"   # same training period as dual momentum
TRAIN_END   = "2018-12-31"   # 2019+ = test period -> do NOT look while choosing
MONTHS  = [6, 8, 10, 12]     # moving-average length
METHODS = ["equal", "slots"] # Method 1 / Method 2

prices = pd.read_csv(ROOT / "data/prices.csv", index_col=0, parse_dates=True).loc["2007-05-30":]
month_starts = prices.groupby(prices.index.to_period("M")).head(1).index
train = prices.loc[TRAIN_START:TRAIN_END]
bil = train["BIL"].pct_change()              # cash return, for Sharpe over cash

results = []
for months in MONTHS:
    sig = above_moving_average(prices, months)
    for method in METHODS:
        w = to_trade_dates(ma_filter_weights(sig, method=method), month_starts)
        w = w.loc[TRAIN_START:TRAIN_END]
        equity = run_backtest(train, w, cost=COST)
        r = daily_returns(equity).dropna()
        results.append({"months": months, "method": method,
                        "sharpe": sharpe(r, bil), "cagr": cagr(equity), "max_dd": max_drawdown(equity)})

df = pd.DataFrame(results)
for col in ["sharpe", "cagr", "max_dd"]:
    print(f"\n{col.upper()}   (rows = moving-average months, columns = method)")
    print(df.pivot(index="months", columns="method", values=col).round(3))

print("\nFor comparison on the same training period (0.1% cost, Sharpe over cash):")
print("Dual momentum  Sharpe 0.64 | CAGR 6.44% | MaxDD -14.11%")
print("60/40          Sharpe 0.65 | CAGR 7.00% | MaxDD -30.35%")
print("S&P 500 (SPY)  Sharpe 0.47 | CAGR 7.96% | MaxDD -50.70%")
