# makes all the equity curve + drawdown charts used in the READMEs
# run: python3 reports/plot_results.py
import sys
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, NullFormatter

ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT))
sys.path.append(str(ROOT / "backtest"))
from config import (LOOKBACKS, TOP_N, TEST_START, COST, MA_MONTHS, MA_METHOD, SECTOR_TOP_N, SECTOR_DATA_FILE,
                    SECTOR_HEDGE_ASSETS, SECTOR_HEDGE_TOP_N, DAA_DATA_FILE, HAA_DATA_FILE, DAA_TOP_N,
                    DAA_BREADTH, DAA_CANARY, CORE_SHARE, CORE_STOCKS, HEDGE_ASSETS, HEDGE_STOCK_SHARE,
                    HEDGE_PICKS, VOL_TARGET, VOL_DAYS)
from engine import run_backtest
from trade_dates import to_trade_dates
from strategies.dual_momentum.dual_momentum import dual_momentum_weights, blended_momentum
from strategies.ma_filter.moving_average import above_moving_average
from strategies.ma_filter.ma_filter import ma_filter_weights
from strategies.daa.momentum_13612w import momentum_13612w
from strategies.daa.daa import daa_weights
from strategies.bases import bases
from strategies.core_satellite.core_satellite import core_satellite_weights
from strategies.hedged_60_40.hedge import hedge_weights
from strategies.vol_scaled_60_40.vol_scaling import vol_scaled


def monthly(weights):
    # month-end signal -> weights on the first trading day of the next month
    return to_trade_dates(weights, month_starts)


# load data and build the weights for every strategy
prices = pd.read_csv(ROOT / "data/prices.csv", index_col=0, parse_dates=True).loc["2007-05-30":]
month_starts = prices.groupby(prices.index.to_period("M")).head(1).index

w_dm = monthly(dual_momentum_weights(blended_momentum(prices, LOOKBACKS), TOP_N))
w_ma = monthly(ma_filter_weights(above_moving_average(prices, MA_MONTHS), method=MA_METHOD))
w5_raw = hedge_weights(prices, HEDGE_ASSETS, stock_share=HEDGE_STOCK_SHARE, picks=HEDGE_PICKS, how="momentum",
                       mom=blended_momentum(prices, LOOKBACKS))
w_5 = monthly(w5_raw).reindex(columns=prices.columns, fill_value=0.0)
w_6 = monthly(vol_scaled(w5_raw, prices, VOL_TARGET, VOL_DAYS)).reindex(columns=prices.columns, fill_value=0.0)

sectors = pd.read_csv(ROOT / SECTOR_DATA_FILE, index_col=0, parse_dates=True).loc["2007-05-30":]
w_sec = monthly(dual_momentum_weights(blended_momentum(sectors, LOOKBACKS), SECTOR_TOP_N))
hedge = sectors.drop(columns="BIL").join(prices[SECTOR_HEDGE_ASSETS + ["BIL"]], how="inner")
w_hedge = monthly(dual_momentum_weights(blended_momentum(hedge, LOOKBACKS), SECTOR_HEDGE_TOP_N))

daa_px = pd.read_csv(ROOT / DAA_DATA_FILE, index_col=0, parse_dates=True)
tip = pd.read_csv(ROOT / HAA_DATA_FILE, index_col=0, parse_dates=True)[["TIP"]]
daa_px = daa_px.join(tip, how="left").loc["2007-05-30":]
daa_mom = momentum_13612w(daa_px)
w_daa1 = monthly(daa_weights(daa_mom, DAA_TOP_N, DAA_BREADTH))
w_daa1 = w_daa1.reindex(columns=daa_px.columns, fill_value=0.0)
w_daa2 = monthly(daa_weights(daa_mom, DAA_TOP_N, len(DAA_CANARY), canary=DAA_CANARY))
w_daa2 = w_daa2.reindex(columns=daa_px.columns, fill_value=0.0)

base = bases()
dm_pool, dm_w = base["Dual momentum"]
sec_pool, sec_w = base["Sector rotation"]
w_dm_core = core_satellite_weights(dm_w, CORE_SHARE["Dual momentum"], CORE_STOCKS["Dual momentum"])
w_sec_core = core_satellite_weights(sec_w, CORE_SHARE["Sector rotation"], CORE_STOCKS["Sector rotation"])

# everything starts on the same date
start = w_dm.index[0]
p = prices.loc[start:]
ms = month_starts[month_starts >= start]

curves = {
    "Dual momentum": run_backtest(p, w_dm.loc[start:], cost=COST),
    "MA filter": run_backtest(p, w_ma.loc[start:], cost=COST),
    "Sector rotation v1 (sectors only)": run_backtest(sectors.loc[start:], w_sec.loc[start:], cost=COST),
    "DAA original": run_backtest(daa_px.loc[start:], w_daa1.loc[start:], cost=COST),
    "DAA best attempt (HYG + BND)": run_backtest(daa_px.loc[start:], w_daa2.loc[start:], cost=COST),
    "Dual momentum + 50% core (60/40)": run_backtest(dm_pool.loc[start:], w_dm_core.loc[start:], cost=COST),
    "Sector rotation + 25% core (40/60)": run_backtest(sec_pool.loc[start:], w_sec_core.loc[start:], cost=COST),
    "Sector rotation v2 (final)": run_backtest(hedge.loc[start:], w_hedge.loc[start:], cost=COST),
    "5. Momentum-hedged 60/40": run_backtest(p, w_5.loc[start:], cost=COST),
    "6. Volatility-scaled 60/40": run_backtest(p, w_6.loc[start:], cost=COST),
    "S&P 500 (SPY)": run_backtest(p[["SPY"]], pd.DataFrame({"SPY": 1.0}, index=ms)),
    "60/40": run_backtest(p[["SPY", "IEF"]], pd.DataFrame({"SPY": 0.6, "IEF": 0.4}, index=ms)),
}
colors = {
    "Dual momentum + 50% core (60/40)": "#DB2777",
    "Sector rotation + 25% core (40/60)": "#0D9488",
    "DAA original": "#FCA5A5",
    "DAA best attempt (HYG + BND)": "#DC2626",
    "Dual momentum": "#2563EB",
    "MA filter": "#16A34A",
    "Sector rotation v1 (sectors only)": "#DC2626",
    "Sector rotation v2 (final)": "#9333EA",
    "5. Momentum-hedged 60/40": "#8C564B",
    "6. Volatility-scaled 60/40": "#CC79A7",
    "S&P 500 (SPY)": "#94A3B8",
    "60/40": "#F59E0B",
}
# benchmarks get a thinner line so my strategies stand out
THIN = ["S&P 500 (SPY)", "60/40", "DAA original"]


def dollars(v, _):
    return f"${v:,.0f}"


def plot(names, title, filename):
    # value of $100 on top, drawdown below
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 7), sharex=True, gridspec_kw={"height_ratios": [3, 1.3]})
    for name in names:
        eq = curves[name]
        lw = 1.4 if name in THIN else 2
        ax1.plot(eq.index, eq, label=name, color=colors[name], lw=lw)
        ax2.plot(eq.index, (eq / eq.cummax() - 1) * 100, color=colors[name], lw=1.2)

    for ax in (ax1, ax2):
        ax.axvspan(pd.Timestamp(TEST_START), p.index[-1], color="#94A3B8", alpha=0.08)   # test period
        ax.grid(alpha=0.3)

    ax1.set_yscale("log")
    ax1.set_yticks([50, 100, 200, 400, 800])
    ax1.yaxis.set_major_formatter(FuncFormatter(dollars))
    ax1.yaxis.set_minor_formatter(NullFormatter())
    ax1.set_ylabel("Value of $100 (log scale)")
    ax1.set_title(title, fontweight="bold", loc="left", fontsize=13, pad=22)
    ax1.text(0, 1.02, "Jun 2008 to Dec 2026, 0.1% cost, shaded = test period",
             transform=ax1.transAxes, fontsize=9, color="#475569")
    ax1.legend(loc="upper left", frameon=False)
    ax2.set_ylabel("Drawdown (%)")

    fig.tight_layout()
    out = ROOT / "reports" / filename
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(f"Saved reports/{filename}")


SPY, SIXTY = "S&P 500 (SPY)", "60/40"
DM, MA = "Dual momentum", "MA filter"
V1, V2 = "Sector rotation v1 (sectors only)", "Sector rotation v2 (final)"
DM_CORE, SEC_CORE = "Dual momentum + 50% core (60/40)", "Sector rotation + 25% core (40/60)"

# one folder per strategy, comparison/ has everything together
plot([DM, SPY, SIXTY], "Dual momentum vs benchmarks", "dual_momentum/dm_vs_benchmarks.png")
plot([MA, SPY, SIXTY], "MA filter vs benchmarks", "ma_filter/ma_vs_benchmarks.png")
plot([MA, DM, SPY], "MA filter vs dual momentum", "ma_filter/ma_vs_dualmom.png")
plot([DM, MA, V2, SPY, SIXTY], "All strategies", "comparison/all_strategies.png")
plot([V1, SPY, SIXTY], "Sector rotation v1 (sectors only) vs benchmarks", "sector_rotation/v1_vs_benchmarks.png")
plot([V1, DM, MA, SPY], "Sector rotation v1 (sectors only) vs earlier strategies", "sector_rotation/v1_vs_earlier.png")
plot([V1, V2, SPY], "Sector rotation v1 vs v2", "sector_rotation/v2_vs_v1.png")
plot([V2, SPY, SIXTY], "Sector rotation vs benchmarks", "sector_rotation/final_vs_benchmarks.png")
plot([V2, DM, MA, SPY], "Sector rotation vs earlier strategies", "sector_rotation/final_vs_earlier.png")
plot(["DAA original", "DAA best attempt (HYG + BND)", SPY, SIXTY], "DAA vs benchmarks", "daa/daa_vs_benchmarks.png")
plot(["DAA best attempt (HYG + BND)", DM, MA, V2, SPY], "DAA vs earlier strategies", "daa/daa_vs_earlier.png")
plot([DM_CORE, DM, SPY, SIXTY], "Dual momentum + 50% core vs benchmarks", "core_satellite/dm_core_vs_benchmarks.png")
plot([SEC_CORE, V2, SPY, SIXTY], "Sector rotation + 25% core vs benchmarks", "core_satellite/sector_core_vs_benchmarks.png")
plot([DM_CORE, SEC_CORE, DM, MA, V2, SPY], "Core + satellite vs earlier strategies", "core_satellite/cs_vs_earlier.png")
H5, H6 = "5. Momentum-hedged 60/40", "6. Volatility-scaled 60/40"
plot([H5, SPY, SIXTY], "Momentum-hedged 60/40 vs benchmarks", "hedged_60_40/h5_vs_benchmarks.png")
plot([H5, DM, SIXTY], "Momentum-hedged 60/40 vs dual momentum", "hedged_60_40/h5_vs_dualmom.png")
plot([H6, SPY, SIXTY], "Volatility-scaled 60/40 vs benchmarks", "vol_scaled_60_40/h6_vs_benchmarks.png")
plot([H6, H5, SIXTY], "Volatility-scaled 60/40 vs momentum-hedged 60/40", "vol_scaled_60_40/h6_vs_h5.png")
