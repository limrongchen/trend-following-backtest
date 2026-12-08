# proof checks: every strategy's locked rules, unchanged, on data that was never used to build them.
#   A. Nov 1992 - Sep 2026, stand-in funds (daily, same engine as the ETF strategies), gold futures from 2000
#   B. 1927 - Sep 2026, Ken French's 10 industries + a 10-year bond built from its yield (+ gold from Sep 1971)
# how each strategy moves to the new data is written in config.py before running
import io
import sys
import runpy
import contextlib
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT))
sys.path.append(str(ROOT / "backtest"))
from config import (COST, TOP_N, LOOKBACKS, MA_MONTHS, MA_METHOD, SECTOR_TOP_N, SECTOR_HEDGE_TOP_N, CORE_SHARE,
                    CORE_STOCKS, HEDGE_STOCK_SHARE, HEDGE_PICKS, RISK_WEIGHT_VOL_DAYS, VOL_TARGET, VOL_DAYS,
                    FRENCH_INDUSTRY_FILE, FRENCH_INDUSTRY_DAILY_FILE, FRENCH_FACTORS_FILE, FRENCH_MOM_FILE,
                    SHILLER_FILE, FRED_GS10_FILE, BOND_YEARS, GOLD_FILE, GOLD_FROM, DATA_END, PROOF_B_VOL_MONTHS,
                    TICKERS, LONG_DATA_FILE)
from metrics import daily_returns, sharpe, max_drawdown
from engine import run_backtest
from trade_dates import to_trade_dates
from strategies.dual_momentum.dual_momentum import dual_momentum_weights, blended_momentum
from strategies.dual_momentum.risk_weighting import risk_weights, month_end_vol
from strategies.ma_filter.moving_average import above_moving_average
from strategies.ma_filter.ma_filter import ma_filter_weights
from strategies.core_satellite.core_satellite import core_satellite_weights
from strategies.hedged_60_40.hedge import hedge_weights
from strategies.vol_scaled_60_40.vol_scaling import vol_scaled

OUT = ROOT / "reports" / "proof"
OUT.mkdir(parents=True, exist_ok=True)


def index_from_returns(r):
    return 100 * (1 + r.fillna(0)).cumprod()


# ======================= A. stand-in funds, daily, Nov 1992 - Sep 2026 =======================
# the same stand-ins as strategies/dual_momentum/long_history.py, now downloaded to DATA_END, plus gold futures
# (GC=F) from Aug 2000. an asset with no data yet is simply not in the pool (same rule as B)
raw = pd.read_csv(ROOT / LONG_DATA_FILE, index_col=0, parse_dates=True).ffill(limit=5).loc[:DATA_END]
efa_r = 0.5 * raw["VEURX"].pct_change(fill_method=None) + 0.5 * raw["VPACX"].pct_change(fill_method=None)
pa = pd.DataFrame({
    "SPY": raw["VFINX"],                                  # Vanguard 500 Index fund
    "QQQ": raw["^NDX"],                                   # Nasdaq-100 index (price only)
    "EFA": index_from_returns(efa_r).where(raw["VEURX"].notna()),
    "TLT": raw["VUSTX"],                                  # Vanguard Long-Term Treasury fund
    "IEF": raw["VFITX"],                                  # Vanguard Intermediate-Term Treasury fund
    "GLD": raw["GC=F"],                                   # gold futures, from Aug 2000
    "DBC": raw["^SPGSCI"],                                # S&P GSCI commodity index (price only)
    "BIL": index_from_returns(raw["^IRX"].shift(1) / 100 / 252),
})[list(TICKERS)]
A_START, A_END = "1992-11-01", "2008-05-31"
ind_d = pd.read_csv(ROOT / FRENCH_INDUSTRY_DAILY_FILE, index_col=0, parse_dates=True)
sect = ind_d.loc[pa.index[0]:pa.index[-1]].apply(index_from_returns)   # industries stand in for sector ETFs
sect.columns = [f"IND_{c}" for c in sect.columns]
pool3 = sect.join(pa[["TLT", "IEF", "GLD", "BIL", "SPY"]], how="inner")
ms_a = pa.loc[A_START:].groupby(pa.loc[A_START:].index.to_period("M")).head(1).index
mom_a = blended_momentum(pa, LOOKBACKS).loc["1992-10-31":]
bil_a = pa["BIL"].pct_change()


def risk_weights_b(mom, vol, top_n):
    # same rule as 1B, but an asset with no history yet (gold) is simply not in the pool that month
    out = pd.DataFrame(0.0, index=mom.index, columns=mom.columns)
    for date, row in mom.iterrows():
        v = vol.loc[date].reindex(row.index.drop("BIL"))
        ok = row.drop("BIL").dropna().index.intersection(v.dropna().index)
        if len(ok) == 0 or pd.isna(row["BIL"]):
            continue
        top = row[ok].nlargest(top_n).index
        share = (1 / v[top]) / (1 / v[top]).sum()
        for t in top:
            if row[t] > row["BIL"]:
                out.loc[date, t] += share[t]
            else:
                out.loc[date, "BIL"] += share[t]
    return out[out.sum(axis=1) > 0]


def hedge_60_40(mom, hedges):
    # strategy 5: 60% stocks + the top 2 hedges that beat cash; a hedge with no history yet is skipped,
    # and if fewer hedges than picks exist, the empty slot is cash
    w = pd.DataFrame(0.0, index=mom.index, columns=["SPY"] + hedges + ["BIL"])
    w["SPY"] = HEDGE_STOCK_SHARE
    share = (1 - HEDGE_STOCK_SHARE) / HEDGE_PICKS
    for d, row in mom[hedges + ["BIL"]].iterrows():
        picks = row[hedges].dropna().nlargest(HEDGE_PICKS)
        for t in picks.index:
            w.loc[d, t if row[t] > row["BIL"] else "BIL"] += share
        w.loc[d, "BIL"] += share * (HEDGE_PICKS - len(picks))
    return w


def curve_a(w, pool=pa, cost=COST):
    w = to_trade_dates(w, ms_a) if not w.index.isin(ms_a).all() else w
    w = w.reindex(columns=pool.columns, fill_value=0.0)
    return run_backtest(pool.loc[w.index[0]:], w, cost=cost)


def stats_a(eq, s=None, e=None):
    r = daily_returns(eq).loc[s:e].dropna()
    return {"Sharpe": round(sharpe(r, bil_a), 2), "MaxDD %": round(max_drawdown(eq.loc[s:e]) * 100, 1)}


w_1a = dual_momentum_weights(mom_a, TOP_N)
sect_cols = list(sect.columns)
mom3 = blended_momentum(pool3[sect_cols + ["TLT", "IEF", "GLD", "BIL"]], LOOKBACKS).loc["1992-10-31":]
w_3v1 = dual_momentum_weights(mom3[sect_cols + ["BIL"]], SECTOR_TOP_N)
w_3v2 = dual_momentum_weights(mom3, SECTOR_HEDGE_TOP_N)
plain5 = hedge_60_40(mom_a, ["TLT", "IEF", "GLD", "DBC"])
sig_a = above_moving_average(pa, MA_MONTHS).loc[mom_a.index[0]:]          # no data yet -> False -> that seat is cash
curves_a = {
    "1A. Dual momentum": curve_a(w_1a),
    "1B. Dual momentum, risk-weighted": curve_a(risk_weights_b(mom_a, month_end_vol(pa, RISK_WEIGHT_VOL_DAYS).reindex(mom_a.index), TOP_N)),
    "2. MA filter": curve_a(ma_filter_weights(sig_a, method=MA_METHOD)),
    "3. Sector rotation (v2)": curve_a(w_3v2, pool3),
    "3 v1. Sectors only": curve_a(w_3v1, pool3),
    "4A. Dual momentum + core": curve_a(core_satellite_weights(w_1a, CORE_SHARE["Dual momentum"], CORE_STOCKS["Dual momentum"])),
    "4B. Sector rotation + core": curve_a(core_satellite_weights(w_3v2.reindex(columns=pool3.columns, fill_value=0.0),
                                                                 CORE_SHARE["Sector rotation"], CORE_STOCKS["Sector rotation"]), pool3),
    "5. Momentum-hedged 60/40": curve_a(plain5),
    "6. Volatility-scaled 60/40": curve_a(vol_scaled(plain5, pa, VOL_TARGET, VOL_DAYS)),
    "S&P 500 (VFINX)": curve_a(pd.DataFrame({"SPY": 1.0}, index=mom_a.index), cost=0),
    "60/40": curve_a(pd.DataFrame({"SPY": 0.6, "IEF": 0.4}, index=mom_a.index), cost=0),
}
A = pd.DataFrame({k: stats_a(v, A_START, A_END) for k, v in curves_a.items()}).T

# strategy 7 is monthly French data: same months, its own table
dec = pd.read_csv(ROOT / FRENCH_MOM_FILE, index_col=0, parse_dates=True)
ff = pd.read_csv(ROOT / FRENCH_FACTORS_FILE, index_col=0, parse_dates=True)
ls = (dec["Hi PRIOR"] - dec["Lo PRIOR"]).reindex(ff.index)
ls_scaled = ls * (0.12 / (ls.rolling(12).std().shift(1) * np.sqrt(12))).clip(upper=1.0)


def monthly_stats(ex):
    ex = ex.dropna()
    eq = (1 + ex + ff["RF"].reindex(ex.index)).cumprod()
    return {"Sharpe": round(ex.mean() / ex.std() * np.sqrt(12), 2), "MaxDD %": round((eq / eq.cummax() - 1).min() * 100, 1)}


A7 = pd.DataFrame({"7A. Long/short": monthly_stats(ls.loc["1992-11":"2008-05"]),
                   "7B. Long/short + volatility scaling": monthly_stats(ls_scaled.loc["1992-11":"2008-05"]),
                   "US stock market": monthly_stats(ff["Mkt-RF"].loc["1992-11":"2008-05"])}).T

# ======================= B. 1927 - Sep 2026, monthly =======================
ind = pd.read_csv(ROOT / FRENCH_INDUSTRY_FILE, index_col=0, parse_dates=True)
sh = pd.read_excel(ROOT / SHILLER_FILE, sheet_name="Data", header=None, skiprows=8, usecols=[0, 6], names=["date", "y"])
sh = sh[pd.to_numeric(sh["date"], errors="coerce").notna() & pd.to_numeric(sh["y"], errors="coerce").notna()]
yr = sh["date"].astype(float).astype(int)
mo = ((sh["date"].astype(float) - yr) * 100).round().astype(int)
sh.index = pd.to_datetime(dict(year=yr, month=mo, day=1)) + pd.offsets.MonthEnd(0)
fred = pd.read_csv(ROOT / FRED_GS10_FILE, index_col=0, parse_dates=True).iloc[:, 0]
fred.index = fred.index + pd.offsets.MonthEnd(0)
y = pd.concat([sh["y"].astype(float), fred.loc[sh.index[-1] + pd.offsets.MonthEnd(1):]]).loc[:DATA_END] / 100
coupon = y.shift(1)
n = 2 * (BOND_YEARS - 1 / 12)
price = coupon / y * (1 - (1 + y / 2) ** -n) + (1 + y / 2) ** -n
bond = (price - 1 + coupon / 12).dropna().rename("BOND")

rets = ind.join(bond, how="inner").join(ff["RF"].rename("BIL"), how="inner").loc[:DATA_END]
have_gold = (ROOT / GOLD_FILE).exists()
if have_gold:
    g = pd.read_csv(ROOT / GOLD_FILE)
    g.index = pd.to_datetime(g.iloc[:, 0]) + pd.offsets.MonthEnd(0)
    gold = g.iloc[:, 1].astype(float).pct_change().rename("GLD")
    rets = rets.join(gold.loc[GOLD_FROM:], how="left")          # NaN before Sep 1971 = not in the pool yet
market = (ff["Mkt-RF"] + ff["RF"]).reindex(rets.index)
rf = rets["BIL"]
industries = list(ind.columns)
hedge_b = ["BOND"] + (["GLD"] if have_gold else [])


def level(r):
    return (1 + r.fillna(0)).cumprod().where(r.notna().cummax())


def monthly_backtest(w, r, cost=COST):
    w = w.shift(1).dropna(how="all").fillna(0.0)
    r = r.reindex(w.index).fillna(0.0)
    value, values, held = 1.0, [], None
    for date in w.index:
        target = w.loc[date]
        if held is not None:
            value -= value * cost * (target - held).abs().sum()
        this = r.loc[date].reindex(target.index).fillna(0.0)
        month = (target * this).sum()
        value *= 1 + month
        held = target * (1 + this) / (1 + month)
        values.append(value)
    return pd.Series(values, index=w.index)


def mom_of(r):
    lv = level(r)
    return sum(lv / lv.shift(lb) - 1 for lb in LOOKBACKS) / len(LOOKBACKS)


mom_b = mom_of(rets).loc["1927-07-31":]                        # GLD stays NaN until it has 12 months of history
pool_1 = industries + hedge_b + ["BIL"]


def dm(cols, n_top):
    # dual momentum that simply skips assets with no history yet (gold before 1972)
    return dual_momentum_weights(mom_b[cols], n_top)


w1 = dm(pool_1, TOP_N)
w3v1 = dm(industries + ["BIL"], SECTOR_TOP_N)
w3v2 = dm(pool_1, SECTOR_HEDGE_TOP_N)
lv = level(rets[industries + hedge_b])
sig = (lv > lv.rolling(MA_MONTHS).mean()).loc[mom_b.index]
sig = sig.where(lv.loc[mom_b.index].notna(), False)
sig["BIL"] = False
w2 = ma_filter_weights(sig, method=MA_METHOD)

# 1B: risk weights, volatility from the last 12 monthly returns (bond and gold only have monthly data)
vol_b = rets[industries + hedge_b].rolling(PROOF_B_VOL_MONTHS).std().loc[mom_b.index]




w1b = risk_weights_b(mom_b[pool_1], vol_b, TOP_N)

rc = rets.copy()
rc["SPY"] = market
rc["IEF"] = rets["BOND"]


def with_core(w, share, stocks):
    w = w.reindex(columns=list(w.columns) + ["SPY", "IEF"], fill_value=0.0) * (1 - share)
    w["SPY"] += share * stocks
    w["IEF"] += share * (1 - stocks)
    return w


# 5: 60% market + 40% in the top 2 hedges that beat cash (only bond, and gold after 1971)
w5 = pd.DataFrame(0.0, index=mom_b.index, columns=["SPY"] + hedge_b + ["BIL"])
w5["SPY"] = HEDGE_STOCK_SHARE
share = (1 - HEDGE_STOCK_SHARE) / HEDGE_PICKS
for d, row in mom_b[hedge_b + ["BIL"]].iterrows():
    picks = row[hedge_b].dropna().nlargest(HEDGE_PICKS)
    for t in picks.index:
        if row[t] > row["BIL"]:
            w5.loc[d, t] += share
        else:
            w5.loc[d, "BIL"] += share
    w5.loc[d, "BIL"] += share * (HEDGE_PICKS - len(picks))      # fewer hedges than picks before 1971 -> cash
rc5 = rc.copy()
rc5["SPY"] = market
# 6: same, stock part cut by min(1, target / 21-day vol of the average daily industry)
mkt_d = ind_d.mean(axis=1)
vol_d = (mkt_d.rolling(VOL_DAYS).std() * np.sqrt(252)).resample("ME").last().reindex(w5.index)
w6 = w5.copy()
cut = w6["SPY"] * (1 - (VOL_TARGET / vol_d).clip(upper=1.0))
w6["SPY"] -= cut
w6["BIL"] += cut

curves_b = {
    "1A. Dual momentum": monthly_backtest(w1, rets),
    "1B. Dual momentum, risk-weighted": monthly_backtest(w1b, rets),
    "2. MA filter": monthly_backtest(w2, rets),
    "3. Sector rotation (v2)": monthly_backtest(w3v2, rets),
    "3 v1. Sectors only": monthly_backtest(w3v1, rets),
    "4A. Dual momentum + core": monthly_backtest(with_core(w1, CORE_SHARE["Dual momentum"], CORE_STOCKS["Dual momentum"]), rc),
    "4B. Sector rotation + core": monthly_backtest(with_core(w3v2, CORE_SHARE["Sector rotation"], CORE_STOCKS["Sector rotation"]), rc),
    "5. Momentum-hedged 60/40": monthly_backtest(w5, rc5),
    "6. Volatility-scaled 60/40": monthly_backtest(w6.dropna(), rc5),
    "US stock market": monthly_backtest(pd.DataFrame({"SPY": 1.0}, index=mom_b.index), rc, cost=0),
    "60/40 (market / bond)": monthly_backtest(pd.DataFrame({"SPY": 0.6, "IEF": 0.4}, index=mom_b.index), rc, cost=0),
}
start_b = max(c.index[0] for c in curves_b.values())
blocks = [(f"{a}-01-01", f"{min(a + 19, 2026)}-12-31") for a in range(1928, 2027, 20)]


def stats_b(eq, s=None, e=None):
    # returns first, then cut, so a period keeps its first month
    ex = (eq.pct_change() - rf.reindex(eq.index)).loc[s:e].dropna()
    eq = eq.loc[s:e]
    return {"Sharpe": round(ex.mean() / ex.std() * np.sqrt(12), 2), "MaxDD %": round((eq / eq.cummax() - 1).min() * 100, 1)}


mkt_blocks = [stats_b(curves_b["US stock market"].loc[start_b:], s, e)["Sharpe"] for s, e in blocks]
B = {}
for name, eq in curves_b.items():
    eq = eq.loc[start_b:]
    row = stats_b(eq)
    wins = sum(stats_b(eq, s, e)["Sharpe"] > m for (s, e), m in zip(blocks, mkt_blocks))
    row["beats market, 20-year blocks"] = "" if name == "US stock market" else f"{wins} of 5"
    B[name] = row
B = pd.DataFrame(B).T
block_tbl = pd.DataFrame({name: [stats_b(eq.loc[start_b:], s, e)["Sharpe"] for s, e in blocks] for name, eq in curves_b.items()},
                         index=[f"{s[:4]}-{e[:4]}" for s, e in blocks]).T
B7 = pd.DataFrame({"7A. Long/short": monthly_stats(ls.loc[start_b:DATA_END]),
                   "7B. Long/short + volatility scaling": monthly_stats(ls_scaled.loc[start_b:DATA_END]),
                   "US stock market": monthly_stats(ff["Mkt-RF"].loc[start_b:DATA_END])}).T

print(f"=== A. Nov 1992 - May 2008 ===\n{A.to_string()}\n\n{A7.to_string()}")
print(f"\n=== B. {start_b:%b %Y} - {curves_b['US stock market'].index[-1]:%b %Y} (gold included: {have_gold}) ===\n{B.to_string()}")
print(f"\n=== B, Sharpe by 20-year block ===\n{block_tbl.to_string()}\n\n{B7.to_string()}")
A.to_csv(OUT / "older_data.csv")
A7.to_csv(OUT / "older_data_7.csv")
B.to_csv(OUT / "century.csv")
block_tbl.to_csv(OUT / "century_blocks.csv")
B7.to_csv(OUT / "century_7.csv")

# ---- charts ----
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, NullFormatter


def chart(curves, picks, title, sub, path, start=None):
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 6.6), sharex=True, gridspec_kw={"height_ratios": [3, 1.3]})
    for name, color, lw in picks:
        eq = curves[name].loc[start:]
        eq = eq / eq.iloc[0]
        ax1.plot(eq.index, eq, color=color, lw=lw, label=name)
        ax2.plot(eq.index, (eq / eq.cummax() - 1) * 100, color=color, lw=1)
    ax1.set_yscale("log")
    ax1.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v:,.0f}" if v >= 1 else f"${v:.2f}"))
    ax1.yaxis.set_minor_formatter(NullFormatter())
    ax1.set_title(title, loc="left", fontweight="bold", pad=18)
    ax1.text(0, 1.01, sub, transform=ax1.transAxes, fontsize=8.5, color="#475569")
    ax1.legend(frameon=False, loc="upper left", fontsize=9)
    ax2.set_ylabel("Drawdown (%)")
    for ax in (ax1, ax2):
        ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


curves_a_old = {k: v.loc[:A_END] for k, v in curves_a.items()}
chart(curves_a_old, [("1A. Dual momentum", "#2563EB", 2), ("2. MA filter", "#16A34A", 1.6),
                 ("6. Volatility-scaled 60/40", "#DC2626", 1.6), ("S&P 500 (VFINX)", "#94A3B8", 1.3),
                 ("60/40", "#F59E0B", 1.3)],
      "Nov 1992 to May 2008: data none of my strategies was built on",
      "Stand-in index funds for the ETFs, gold futures from 2000. Value of $1, log scale. 0.1% cost.", OUT / "older_data.png")
chart(curves_b, [("1A. Dual momentum", "#2563EB", 1.8), ("3. Sector rotation (v2)", "#9333EA", 1.4),
                 ("6. Volatility-scaled 60/40", "#DC2626", 1.4), ("US stock market", "#94A3B8", 1.3),
                 ("60/40 (market / bond)", "#F59E0B", 1.2)],
      "1927 to 2026: my rules on 99 years of US industries, bonds and (from 1971) gold",
      "Ken French's 10 industries, a 10-year bond built from its yield, gold from Sep 1971. Value of $1, log scale.",
      OUT / "century.png", start=start_b)
print("Saved reports/proof/older_data.png and century.png")


# ======================= same assets in every period (B) =======================
from config import PROOF_PERIODS, PROOF_BOOT_RUNS, PROOF_BOOT_BLOCK_MONTHS


def periods_table(curves, stats, start):
    out = {}
    for name, eq in curves.items():
        eq = eq.loc[start:]
        out[name] = {f"{k} Sharpe": stats(eq, s, e)["Sharpe"] for k, (s, e) in PROOF_PERIODS.items()}
    return pd.DataFrame(out).T


def bootstrap(ex, market, block, runs=PROOF_BOOT_RUNS, per_year=12, seed=0, batch=250):
    # ex: excess returns (strategies + market), same rows. every column is resampled with the SAME blocks,
    # so a strategy and the market always face the same made-up history. done in batches to save memory.
    rng = np.random.default_rng(seed)
    x = ex.to_numpy()
    n = len(x)
    sh = []
    for b in range(0, runs, batch):
        k = min(batch, runs - b)
        starts = rng.integers(0, n - block + 1, size=(k, int(np.ceil(n / block))))
        idx = (starts[:, :, None] + np.arange(block)).reshape(k, -1)[:, :n]
        smp = x[idx]
        sh.append(smp.mean(1) / smp.std(1, ddof=1) * np.sqrt(per_year))
    sh = np.vstack(sh)
    m = list(ex.columns).index(market)
    rows = {}
    for j, c in enumerate(ex.columns):
        rows[c] = {"Sharpe": round(x[:, j].mean() / x[:, j].std(ddof=1) * np.sqrt(per_year), 2),
                   "95% low": round(np.percentile(sh[:, j], 2.5), 2), "95% high": round(np.percentile(sh[:, j], 97.5), 2),
                   "runs beating market %": "" if j == m else int(round((sh[:, j] > sh[:, m]).mean() * 100))}
    return pd.DataFrame(rows).T


PB = periods_table(curves_b, stats_b, start_b)
ts, te = PROOF_PERIODS["test"]
exb = pd.DataFrame({k: (v.pct_change() - rf.reindex(v.index)).loc[ts:te] for k, v in curves_b.items()}).dropna()
LB = bootstrap(exb, "US stock market", PROOF_BOOT_BLOCK_MONTHS)
print(f"\n=== B, same assets, every period ===\n{PB.to_string()}\n\n=== B, luck test on the test period ===\n{LB.to_string()}")
PB.to_csv(OUT / "century_periods.csv")
LB.to_csv(OUT / "century_luck.csv")

PA = periods_table(curves_a, stats_a, A_START)
exa = pd.DataFrame({k: (daily_returns(v) - bil_a.reindex(v.index)).loc[ts:te] for k, v in curves_a.items()}).dropna()
LA = bootstrap(exa, "S&P 500 (VFINX)", 21, per_year=252)
print(f"\n=== A, same assets, every period ===\n{PA.to_string()}\n\n=== A, luck test on the test period ===\n{LA.to_string()}")
PA.to_csv(OUT / "older_data_periods.csv")
LA.to_csv(OUT / "older_data_luck.csv")

# luck test on the WHOLE of each data set (more years = a much better answer than 8 years)
exb_all = pd.DataFrame({k: (v.pct_change() - rf.reindex(v.index)).loc[start_b:] for k, v in curves_b.items()}).dropna()
exa_all = pd.DataFrame({k: (daily_returns(v) - bil_a.reindex(v.index)).loc[A_START:] for k, v in curves_a.items()}).dropna()
LB_all = bootstrap(exb_all, "US stock market", PROOF_BOOT_BLOCK_MONTHS)
LA_all = bootstrap(exa_all, "S&P 500 (VFINX)", 21, per_year=252)
print(f"\n=== B, luck test on all {len(exb_all)} months ===\n{LB_all.to_string()}\n\n=== A, luck test on all of {exa_all.index[0]:%b %Y} - {exa_all.index[-1]:%b %Y} ===\n{LA_all.to_string()}")
LB_all.to_csv(OUT / "century_luck_all.csv")
LA_all.to_csv(OUT / "older_data_luck_all.csv")

# ---- one markdown file with every table, so the numbers on the checks pages can be traced back here ----
parts = ["# Proof checks: every table\n",
         "Generated by `reports/proof_checks.py`. Rules are in `config.py`. 0.1% cost, Sharpe over cash.\n",
         "## A. Stand-in funds, Nov 1992 - May 2008\n", A.to_markdown(), "\n", A7.to_markdown(),
         "\n## A. Same assets, every period\n", PA.to_markdown(),
         "\n## A. Luck test, test period (21-day blocks, 5000 runs)\n", LA.to_markdown(),
         f"\n## A. Luck test, all of {exa_all.index[0]:%b %Y} - {exa_all.index[-1]:%b %Y}\n", LA_all.to_markdown(),
         f"\n## B. 10 industries + bond + gold, {start_b:%b %Y} - Sep 2026\n", B.to_markdown(), "\n", block_tbl.to_markdown(),
         "\n", B7.to_markdown(),
         "\n## B. Same assets, every period\n", PB.to_markdown(),
         "\n## B. Luck test, test period (3-month blocks, 5000 runs)\n", LB.to_markdown(),
         f"\n## B. Luck test, all {len(exb_all)} months\n", LB_all.to_markdown(), "\n"]
(ROOT / "reports" / "comparison" / "proof_checks.md").write_text("\n".join(parts))
print("Saved reports/comparison/proof_checks.md")

# ======================= strategy 7: the same checks on its own data (Ken French, monthly, before costs) =======================
ex7 = pd.DataFrame({"7A. Long/short": ls, "7B. Long/short + volatility scaling": ls_scaled,
                    "US stock market": ff["Mkt-RF"]}).loc[start_b:DATA_END].dropna()


def sh7(x):
    return round(x.mean() / x.std() * np.sqrt(12), 2)


S7 = {}
mk_blocks7 = [sh7(ex7["US stock market"].loc[s:e]) for s, e in blocks]
L7 = {"luck test": bootstrap(ex7.loc[ts:te], "US stock market", PROOF_BOOT_BLOCK_MONTHS),
      "luck 34 years": bootstrap(ex7.loc[A_START:DATA_END], "US stock market", PROOF_BOOT_BLOCK_MONTHS),
      "luck all": bootstrap(ex7, "US stock market", PROOF_BOOT_BLOCK_MONTHS)}
for c in ex7.columns:
    row = {f"{k} Sharpe": sh7(ex7[c].loc[(s or start_b):e]) for k, (s, e) in PROOF_PERIODS.items()}
    for k, t in L7.items():
        row[k] = t.loc[c, "runs beating market %"]
    row["blocks won"] = "" if c == "US stock market" else sum(sh7(ex7[c].loc[s:e]) > m for (s, e), m in zip(blocks, mk_blocks7))
    S7[c] = row
S7 = pd.DataFrame(S7).T
print(f"\n=== strategy 7, same checks ===\n{S7.to_string()}")
S7.to_csv(OUT / "strategy7_checks.csv")
with open(ROOT / "reports" / "comparison" / "proof_checks.md", "a") as f:
    f.write("\n## Strategy 7, same checks (Ken French monthly, before costs)\n\n" + S7.to_markdown() + "\n")

# ---- long-run chart for the front page: every strategy vs the S&P 500 on 34 years of stand-in funds ----
# same colours as the test-period chart (reports/headline.py): one colour per strategy, B versions dashed
LONG_SHOW = [("1A. Dual momentum", "#0072B2", 2.2, "-"), ("1B. Dual momentum, risk-weighted", "#0072B2", 1.5, "--"),
             ("2. MA filter", "#009E73", 1.7, "-"), ("3. Sector rotation (v2)", "#6A3D9A", 1.7, "-"),
             ("4A. Dual momentum + core", "#D55E00", 1.7, "-"), ("4B. Sector rotation + core", "#D55E00", 1.5, "--"),
             ("5. Momentum-hedged 60/40", "#8C564B", 1.7, "-"), ("6. Volatility-scaled 60/40", "#CC79A7", 1.7, "-"),
             ("60/40", "#111827", 1.4, ":"), ("S&P 500 (VFINX)", "#9CA3AF", 2.0, "-")]
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(13.5, 7.4), sharex=True, gridspec_kw={"height_ratios": [3, 1.3]})
for name, color, lw, sty in LONG_SHOW:
    eq = curves_a[name].loc[A_START:DATA_END]
    eq = eq / eq.iloc[0]
    conf = LA_all.loc[name, "runs beating market %"]
    extra = "" if conf == "" or pd.isna(conf) else f", confidence {int(float(conf))}%"
    ax1.plot(eq.index, eq, color=color, lw=lw, ls=sty,
             label=f"{name}\n\\$1 became \\${eq.iloc[-1]:.0f}, Sharpe {LA_all.loc[name, 'Sharpe']:.2f}{extra}")
    ax2.plot(eq.index, (eq / eq.cummax() - 1) * 100, color=color, lw=0.9, ls=sty)
for ax in (ax1, ax2):
    ax.axvspan(pd.Timestamp("2008-06-01"), pd.Timestamp("2018-12-31"), color="#94A3B8", alpha=0.07)
    ax.axvspan(pd.Timestamp("2019-01-01"), pd.Timestamp(DATA_END), color="#94A3B8", alpha=0.16)
    ax.grid(alpha=0.3)
ax1.set_yscale("log")
ax1.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v:,.0f}"))
ax1.yaxis.set_minor_formatter(NullFormatter())
ax1.set_yticks([1, 2, 5, 10, 20, 30])
ax1.set_ylabel("Value of $1 (log scale)")
ax1.set_title("1992 to 2026: every strategy vs the S&P 500 over 34 years", loc="left", fontweight="bold", fontsize=12.5, pad=20)
ax1.text(0, 1.015, "Index funds tracking the same markets as my ETFs, one asset list throughout. 0.1% cost. "
         "Light shading = training, darker = test. Dashed = B versions.", transform=ax1.transAxes, fontsize=8.4, color="#475569")
ax1.legend(loc="upper left", bbox_to_anchor=(1.01, 1.0), frameon=False, fontsize=8.2, labelspacing=0.85, handlelength=2.6)
ax2.set_ylabel("Drawdown (%)")
fig.tight_layout()
fig.savefig(OUT / "long_run.png", dpi=150)
pd.Series({name: round(curves_a[name].loc[A_START:DATA_END].iloc[-1] / curves_a[name].loc[A_START:DATA_END].iloc[0], 1)
           for name, *_ in LONG_SHOW}, name="value of $1").to_csv(OUT / "long_run_end.csv")
plt.close(fig)
print("Saved reports/proof/long_run.png")
