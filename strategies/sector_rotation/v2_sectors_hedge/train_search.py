# v2: 9 sectors + TLT, IEF, GLD (+ cash). try top 1 to 12 on training,
# plus a few control groups to see which rule actually does the work
import sys
from pathlib import Path
import pandas as pd
sys.path.append(str(Path(__file__).resolve().parents[3]))
from strategies.sector_rotation.common import load_data, momentum_weights, sharpe_se, TRAIN_START, TRAIN_END
from config import COST, TOP_N
from metrics import report, daily_returns, sharpe
from engine import run_backtest

prices, sectors, hedge, month_starts = load_data()
bil = prices["BIL"].pct_change()
risky = hedge.columns.drop("BIL")   # the 12 things it can pick


def train_run(pool, weights):
    w = weights.loc[TRAIN_START:TRAIN_END]
    return run_backtest(pool.loc[w.index[0]:TRAIN_END], w, cost=COST)


print("v2 SECTORS + HEDGE, training period (0.1% cost, Sharpe over cash)")
sharpes = {}
for n in range(1, len(risky) + 1):
    eq = train_run(hedge, momentum_weights(hedge, n, month_starts))
    report(f"top {n}", eq, bil)
    sharpes[n] = sharpe(daily_returns(eq).dropna(), bil)

print("\nControl groups (same period):")
equal = pd.DataFrame(1 / len(risky), index=month_starts, columns=risky)   # all 12, never goes to cash
report("All 12, no filter", train_run(hedge[risky], equal), bil)
report("v1 sectors top 4", train_run(sectors, momentum_weights(sectors, 4, month_starts)), bil)
report("Dual momentum", train_run(prices, momentum_weights(prices, TOP_N, month_starts)), bil)

# is the best one really better, or is it just noise?
years = (pd.Timestamp(TRAIN_END) - pd.Timestamp(TRAIN_START)).days / 365.25
best = max(sharpes, key=sharpes.get)
se = sharpe_se(sharpes[best], years)
print(f"\nBest: top {best}, Sharpe {sharpes[best]:.2f}. Standard error over {years:.1f} years = {se:.2f}")
print(f"95% range for that Sharpe: {sharpes[best] - 1.96 * se:.2f} to {sharpes[best] + 1.96 * se:.2f}")

# everything within 0.05 of the best counts as the same, then take the middle one
plateau = [n for n, s in sharpes.items() if sharpes[best] - s < 0.05]
print(f"Within 0.05 of the best (far smaller than the error): top {plateau}")
print(f"-> differences are noise, so pick the middle of the plateau: top {plateau[len(plateau) // 2]}")
