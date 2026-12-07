import sys
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, NullFormatter

ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT))
sys.path.append(str(ROOT / "backtest"))
from config import LOOKBACKS, TOP_N, TEST_START, COST, MA_MONTHS, MA_METHOD
from engine import run_backtest
from trade_dates import to_trade_dates
from strategies.dual_momentum.dual_momentum import dual_momentum_weights, blended_momentum
from strategies.ma_filter.moving_average import above_moving_average
from strategies.ma_filter.ma_filter import ma_filter_weights

# 1. setup: both locked strategies, from the same start date
prices = pd.read_csv(ROOT / "data/prices.csv", index_col=0, parse_dates=True).loc["2007-05-30":]
month_starts = prices.groupby(prices.index.to_period("M")).head(1).index
w_dm = to_trade_dates(dual_momentum_weights(blended_momentum(prices, LOOKBACKS), TOP_N), month_starts)
w_ma = to_trade_dates(ma_filter_weights(above_moving_average(prices, MA_MONTHS), method=MA_METHOD), month_starts)
start = w_dm.index[0]
p = prices.loc[start:]
ms = month_starts[month_starts >= start]

# 2. all equity curves
curves = {
    "Dual momentum": run_backtest(p, w_dm.loc[start:], cost=COST),
    "MA filter":     run_backtest(p, w_ma.loc[start:], cost=COST),
    "S&P 500 (SPY)": run_backtest(p[["SPY"]], pd.DataFrame({"SPY": 1.0}, index=ms)),
    "60/40":         run_backtest(p[["SPY", "IEF"]], pd.DataFrame({"SPY": 0.6, "IEF": 0.4}, index=ms)),
}
colors = {"Dual momentum": "#2563EB", "MA filter": "#16A34A", "S&P 500 (SPY)": "#94A3B8", "60/40": "#F59E0B"}


def plot(names, title, filename):
    """Equity curve (top) and drawdown (bottom) for the chosen strategies."""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 7), sharex=True,
                                   gridspec_kw={"height_ratios": [3, 1.3]})
    for name in names:
        eq = curves[name]
        bold = name in ("Dual momentum", "MA filter")
        ax1.plot(eq.index, eq, label=name, color=colors[name], lw=2 if bold else 1.4)
        ax2.plot(eq.index, (eq / eq.cummax() - 1) * 100, color=colors[name], lw=1.2)

    for ax in (ax1, ax2):
        ax.axvspan(pd.Timestamp(TEST_START), p.index[-1], color="#94A3B8", alpha=0.08)   # shade the test period
        ax.grid(alpha=0.3)

    ax1.set_yscale("log")
    ax1.set_yticks([50, 100, 200, 400, 800])
    ax1.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v:,.0f}"))
    ax1.yaxis.set_minor_formatter(NullFormatter())
    ax1.set_ylabel("Value of $100 (log scale)")
    ax1.set_title(f"{title}, Jun 2008 – Dec 2026 (0.1% cost, shaded = test period)", fontweight="bold", loc="left")
    ax1.legend(loc="upper left", frameon=False)
    ax2.set_ylabel("Drawdown (%)")

    fig.tight_layout()
    fig.savefig(ROOT / "reports" / filename, dpi=150)
    plt.close(fig)
    print(f"Saved reports/{filename}")


# 3. three charts
plot(["Dual momentum", "S&P 500 (SPY)", "60/40"], "Dual momentum vs benchmarks", "equity_curve.png")
plot(["MA filter", "S&P 500 (SPY)", "60/40"], "MA filter vs benchmarks", "ma_vs_benchmarks.png")
plot(["Dual momentum", "MA filter"], "MA filter vs dual momentum", "ma_vs_dualmom.png")
plot(["Dual momentum", "MA filter", "S&P 500 (SPY)", "60/40"], "All strategies", "all_strategies.png")
