import sys
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, NullFormatter

ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT))
sys.path.append(str(ROOT / "backtest"))
from config import (LOOKBACKS, TOP_N, TEST_START, COST, MA_MONTHS, MA_METHOD,
                    SECTOR_TOP_N, SECTOR_DATA_FILE,
                    SECTOR_HEDGE_ASSETS, SECTOR_HEDGE_TOP_N,
                    DAA_DATA_FILE, HAA_DATA_FILE, DAA_TOP_N, DAA_BREADTH, DAA_CANARY)
from strategies.daa.momentum_13612w import momentum_13612w
from strategies.daa.daa import daa_weights
from strategies.bases import bases
from strategies.core_satellite.core_satellite import core_satellite_weights
from config import CORE_SHARE, CORE_STOCKS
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
sectors = pd.read_csv(ROOT / SECTOR_DATA_FILE, index_col=0, parse_dates=True).loc["2007-05-30":]
w_sec = to_trade_dates(dual_momentum_weights(blended_momentum(sectors, LOOKBACKS), SECTOR_TOP_N), month_starts)
hedge = sectors.drop(columns="BIL").join(prices[SECTOR_HEDGE_ASSETS + ["BIL"]], how="inner")
w_hedge = to_trade_dates(dual_momentum_weights(blended_momentum(hedge, LOOKBACKS), SECTOR_HEDGE_TOP_N), month_starts)
daa_px = pd.read_csv(ROOT / DAA_DATA_FILE, index_col=0, parse_dates=True).join(
    pd.read_csv(ROOT / HAA_DATA_FILE, index_col=0, parse_dates=True)[["TIP"]], how="left").loc["2007-05-30":]
daa_mom = momentum_13612w(daa_px)
w_daa1 = to_trade_dates(daa_weights(daa_mom, DAA_TOP_N, DAA_BREADTH), month_starts).reindex(columns=daa_px.columns, fill_value=0.0)
w_daa2 = to_trade_dates(daa_weights(daa_mom, DAA_TOP_N, len(DAA_CANARY), canary=DAA_CANARY), month_starts).reindex(columns=daa_px.columns, fill_value=0.0)
start = w_dm.index[0]
p = prices.loc[start:]
ms = month_starts[month_starts >= start]

# 2. all equity curves
curves = {
    "Dual momentum": run_backtest(p, w_dm.loc[start:], cost=COST),
    "MA filter":     run_backtest(p, w_ma.loc[start:], cost=COST),
    "Sector rotation v1 (sectors only)": run_backtest(sectors.loc[start:], w_sec.loc[start:], cost=COST),
    "DAA original": run_backtest(daa_px.loc[start:], w_daa1.loc[start:], cost=COST),
    "DAA best attempt (HYG + BND)": run_backtest(daa_px.loc[start:], w_daa2.loc[start:], cost=COST),
    "Dual momentum + 50% core (60/40)": run_backtest(bases()["Dual momentum"][0].loc[start:], core_satellite_weights(bases()["Dual momentum"][1], CORE_SHARE["Dual momentum"], CORE_STOCKS["Dual momentum"]).loc[start:], cost=COST),
    "Sector rotation + 25% core (40/60)": run_backtest(bases()["Sector rotation"][0].loc[start:], core_satellite_weights(bases()["Sector rotation"][1], CORE_SHARE["Sector rotation"], CORE_STOCKS["Sector rotation"]).loc[start:], cost=COST),
    "Sector rotation v2 (final)": run_backtest(hedge.loc[start:], w_hedge.loc[start:], cost=COST),
    "S&P 500 (SPY)": run_backtest(p[["SPY"]], pd.DataFrame({"SPY": 1.0}, index=ms)),
    "60/40":         run_backtest(p[["SPY", "IEF"]], pd.DataFrame({"SPY": 0.6, "IEF": 0.4}, index=ms)),
}
colors = {"Dual momentum + 50% core (60/40)": "#DB2777", "Sector rotation + 25% core (40/60)": "#0D9488", "DAA original": "#FCA5A5", "DAA best attempt (HYG + BND)": "#DC2626", "Dual momentum": "#2563EB", "MA filter": "#16A34A", "Sector rotation v1 (sectors only)": "#DC2626", "Sector rotation v2 (final)": "#9333EA", "S&P 500 (SPY)": "#94A3B8", "60/40": "#F59E0B"}


def plot(names, title, filename):
    """Equity curve (top) and drawdown (bottom) for the chosen strategies."""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 7), sharex=True,
                                   gridspec_kw={"height_ratios": [3, 1.3]})
    for name in names:
        eq = curves[name]
        bold = name in ("Dual momentum + 50% core (60/40)", "Sector rotation + 25% core (40/60)", "DAA best attempt (HYG + BND)", "Dual momentum", "MA filter", "Sector rotation v1 (sectors only)", "Sector rotation v2 (final)")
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
    ax1.set_title(title, fontweight="bold", loc="left", fontsize=13, pad=22)
    ax1.text(0, 1.02, "Jun 2008 to Dec 2026, 0.1% cost, shaded = test period", transform=ax1.transAxes, fontsize=9, color="#475569")
    ax1.legend(loc="upper left", frameon=False)
    ax2.set_ylabel("Drawdown (%)")

    fig.tight_layout()
    out = ROOT / "reports" / filename
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(f"Saved reports/{filename}")


# 3. charts, one folder per strategy (comparison/ = all together)
plot(["Dual momentum", "S&P 500 (SPY)", "60/40"], "Dual momentum vs benchmarks", "dual_momentum/dm_vs_benchmarks.png")
plot(["MA filter", "S&P 500 (SPY)", "60/40"], "MA filter vs benchmarks", "ma_filter/ma_vs_benchmarks.png")
plot(["MA filter", "Dual momentum", "S&P 500 (SPY)"], "MA filter vs dual momentum", "ma_filter/ma_vs_dualmom.png")
plot(["Dual momentum", "MA filter", "Sector rotation v2 (final)", "S&P 500 (SPY)", "60/40"], "All strategies", "comparison/all_strategies.png")
plot(["Sector rotation v1 (sectors only)", "S&P 500 (SPY)", "60/40"], "Sector rotation v1 (sectors only) vs benchmarks", "sector_rotation/v1_vs_benchmarks.png")
plot(["Sector rotation v1 (sectors only)", "Dual momentum", "MA filter", "S&P 500 (SPY)"], "Sector rotation v1 (sectors only) vs earlier strategies", "sector_rotation/v1_vs_earlier.png")
plot(["Sector rotation v1 (sectors only)", "Sector rotation v2 (final)", "S&P 500 (SPY)"], "Sector rotation v1 vs v2", "sector_rotation/v2_vs_v1.png")
plot(["Sector rotation v2 (final)", "S&P 500 (SPY)", "60/40"], "Sector rotation vs benchmarks", "sector_rotation/final_vs_benchmarks.png")
plot(["Sector rotation v2 (final)", "Dual momentum", "MA filter", "S&P 500 (SPY)"], "Sector rotation vs earlier strategies", "sector_rotation/final_vs_earlier.png")
plot(["DAA original", "DAA best attempt (HYG + BND)", "S&P 500 (SPY)", "60/40"], "DAA vs benchmarks", "daa/daa_vs_benchmarks.png")
plot(["DAA best attempt (HYG + BND)", "Dual momentum", "MA filter", "Sector rotation v2 (final)", "S&P 500 (SPY)"], "DAA vs earlier strategies", "daa/daa_vs_earlier.png")
plot(["Dual momentum + 50% core (60/40)", "Dual momentum", "S&P 500 (SPY)", "60/40"], "Dual momentum + 50% core vs benchmarks", "core_satellite/dm_core_vs_benchmarks.png")
plot(["Sector rotation + 25% core (40/60)", "Sector rotation v2 (final)", "S&P 500 (SPY)", "60/40"], "Sector rotation + 25% core vs benchmarks", "core_satellite/sector_core_vs_benchmarks.png")
plot(["Dual momentum + 50% core (60/40)", "Sector rotation + 25% core (40/60)", "Dual momentum", "MA filter", "Sector rotation v2 (final)", "S&P 500 (SPY)"], "Core + satellite vs earlier strategies", "core_satellite/cs_vs_earlier.png")
