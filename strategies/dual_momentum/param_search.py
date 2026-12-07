import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]                 # the project folder
sys.path.append(str(ROOT))
sys.path.append(str(ROOT / "backtest"))
from metrics import daily_returns, cagr, sharpe, max_drawdown
from engine import run_backtest
from strategies.dual_momentum.momentum import momentum
from trade_dates import to_trade_dates
from strategies.dual_momentum.dual_momentum import dual_momentum_weights, blended_momentum


# check the best parameter for the dual momentum strategy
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


# --- Option 2: blended lookbacks (training period only) ---
print("\nBLENDED MOMENTUM (training period)")
for combo in [(3, 6, 12), (1, 3, 6, 12), (3, 6, 9, 12)]:
    mom = blended_momentum(prices, combo)
    for n in [2, 3, 4]:
        w = to_trade_dates(dual_momentum_weights(mom, n), month_starts).loc[TRAIN_START:TRAIN_END]
        equity = run_backtest(train, w)
        r = daily_returns(equity).dropna()
        print(f"{str(combo):14s} top {n} | Sharpe {sharpe(r):.2f} | CAGR {cagr(equity):.2%} | MaxDD {max_drawdown(equity):.2%}")