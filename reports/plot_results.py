import sys
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, NullFormatter

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent / "backtest"))
from config import LOOKBACKS, TOP_N, TEST_START, COST
from engine import run_backtest
from portfolio.dual_momentum import dual_momentum_weights, to_trade_dates, blended_momentum

# 1. same setup as run_test.py
prices = pd.read_csv("data/prices.csv", index_col=0, parse_dates=True).loc["2007-05-30":]
month_starts = prices.groupby(prices.index.to_period("M")).head(1).index
w = to_trade_dates(dual_momentum_weights(blended_momentum(prices, LOOKBACKS), TOP_N), month_starts)
start = w.index[0]
p = prices.loc[start:]
ms = month_starts[month_starts >= start]

# 2. three equity curves
curves = {
    "Dual momentum (0.1% cost)": run_backtest(p, w, cost=COST),
    "S&P 500 (SPY)":  run_backtest(p[["SPY"]], pd.DataFrame({"SPY": 1.0}, index=ms)),
    "60/40":          run_backtest(p[["SPY", "IEF"]], pd.DataFrame({"SPY": 0.6, "IEF": 0.4}, index=ms)),
}
colors = {"Dual momentum (0.1% cost)": "#2563EB", "S&P 500 (SPY)": "#94A3B8", "60/40": "#F59E0B"}

# 3. two panels: equity on top, drawdown below  (ax1 and ax2 are created HERE)
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 7), sharex=True,
                               gridspec_kw={"height_ratios": [3, 1.3]})
for name, eq in curves.items():
    ax1.plot(eq.index, eq, label=name, color=colors[name], lw=2 if name.startswith("Dual") else 1.4)
    ax2.plot(eq.index, (eq / eq.cummax() - 1) * 100, color=colors[name], lw=1.2)

for ax in (ax1, ax2):
    ax.axvspan(pd.Timestamp(TEST_START), p.index[-1], color="#22C55E", alpha=0.07)   # shade the test period
    ax.grid(alpha=0.3)

# 4. style the top panel (only possible AFTER ax1 exists)
ax1.set_yscale("log")
ax1.set_yticks([50, 100, 200, 400, 800])
ax1.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v:,.0f}"))
ax1.yaxis.set_minor_formatter(NullFormatter())
ax1.set_ylabel("Value of $100 (log scale)")
ax1.set_title("Dual momentum strategy vs benchmarks, Jun 2008 – Dec 2026", fontweight="bold", loc="left")
ax1.legend(loc="upper left", frameon=False)
ax2.set_ylabel("Drawdown (%)")

# 5. save
fig.tight_layout()
fig.savefig("reports/equity_curve.png", dpi=150)
print("Saved reports/equity_curve.png")
