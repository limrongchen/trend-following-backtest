# strategy 5, second search (rules in config.py, "second search", written before running):
# how much in stocks, which hedges, how many. TRAINING ONLY (2008-06 to 2018-12).
# this came after I had seen the test, so whatever it picks is checked on 1992-2008 data it wasn't picked on
import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT))
sys.path.append(str(ROOT / "backtest"))
from config import (COST, LOOKBACKS, HEDGE2_STOCK_SHARES, HEDGE2_POOLS, HEDGE2_PICKS, HEDGE2_DATA_FILE, HEDGE2_HOW,
                    HEDGE_CORR_DAYS,
                    VOL_TARGETS, VOL_WINDOWS, RISK_MAX_DD)
from metrics import daily_returns, cagr, sharpe, max_drawdown
from engine import run_backtest
from trade_dates import to_trade_dates
from strategies.dual_momentum.dual_momentum import blended_momentum
from strategies.hedged_60_40.hedge import hedge_weights
from strategies.vol_scaled_60_40.vol_scaling import vol_scaled

TRAIN = ("2008-06-02", "2018-12-31")
OUT = ROOT / "reports" / "hedged_60_40"
prices = pd.read_csv(ROOT / HEDGE2_DATA_FILE, index_col=0, parse_dates=True).loc["2007-03-01":]
ms = prices.groupby(prices.index.to_period("M")).head(1).index
bil = prices["BIL"].pct_change()
mom = blended_momentum(prices, LOOKBACKS)


def stats(w, cost=COST, s=TRAIN[0], e=TRAIN[1]):
    w = w.loc[s:e].reindex(columns=prices.columns, fill_value=0.0)
    eq = run_backtest(prices.loc[w.index[0]:e], w, cost=cost)
    r = daily_returns(eq).dropna()
    return {"Sharpe": round(sharpe(r, bil), 2), "CAGR %": round(cagr(eq) * 100, 1), "MaxDD %": round(max_drawdown(eq) * 100, 1)}


def plan(share, pool, n, how="momentum"):
    return hedge_weights(prices, pool, stock_share=share, picks=n, how=how, mom=mom, corr_days=HEDGE_CORR_DAYS)


# ---- 1) the grid ----
rows = []
for share in HEDGE2_STOCK_SHARES:
    fixed = stats(pd.DataFrame({"SPY": share, "IEF": 1 - share}, index=ms), cost=0)
    for pname, pool in HEDGE2_POOLS.items():
        for how in HEDGE2_HOW:
            for n in HEDGE2_PICKS:
                st = stats(to_trade_dates(plan(share, pool, n, how), ms))
                rows.append({"stocks": share, "how": how, "pool": pname, "picks": n, **st, "fixed mix Sharpe": fixed["Sharpe"]})
grid = pd.DataFrame(rows)
best = grid["Sharpe"].max()
grid["on plateau"] = grid["Sharpe"] >= best - 0.05

# ---- 2) the pick rule from config ----
plat = grid[grid["on plateau"]]
shares = sorted(plat["stocks"].unique())
share = shares[(len(shares) - 1) // 2]
at = plat[plat["stocks"] == share]
how = "momentum" if (at["how"] == "momentum").any() else "correlation"
at = at[at["how"] == how]
simple = "original 4"
pname = simple if (at["pool"] == simple).any() else at["pool"].iloc[0]
picks = sorted(at[at["pool"] == pname]["picks"])
n = picks[(len(picks) - 1) // 2]
pool = HEDGE2_POOLS[pname]
print(f"=== grid, training 2008-2018 (best Sharpe {best}) ===\n{grid.to_string(index=False)}")
print(f"\nplateau stock shares: {shares} -> {share:.0%}. method: {how}. pool: {pname}. picks on plateau: {picks} -> {n}")

# ---- 3) why each hedge (shown, not used to pick): Sharpe drop when it's taken out of the big pool ----
big = HEDGE2_POOLS["original 4 + TIP, SHY, UUP"]
full = stats(to_trade_dates(plan(share, big, n, how), ms))["Sharpe"]
loo = {t: round(full - stats(to_trade_dates(plan(share, [x for x in big if x != t], n, how), ms))["Sharpe"], 2) for t in big}
d = prices.pct_change().loc[TRAIN[0]:TRAIN[1]]
crash = prices.loc["2008-06-02":"2009-03-09"]
prof = pd.DataFrame({
    "corr with SPY (daily)": d[big].corrwith(d["SPY"]).round(2),
    "return Jun 2008 - Mar 2009 %": ((crash[big].iloc[-1] / crash[big].iloc[0] - 1) * 100).round(1),
    "return per year, training %": ((prices.loc[TRAIN[1], big] / prices.loc[TRAIN[0], big]) ** (1 / 10.58) * 100 - 100).round(1),
    "Sharpe lost if taken out": pd.Series(loo)})
print(f"\n=== each hedge on training (stocks {share:.0%}, top {n}, big pool Sharpe {full}) ===\n{prof.to_string()}")

# ---- 4) strategy 6 on top of the new strategy 5: same grid and rule as before ----
base = plan(share, pool, n, how)
base_st = stats(to_trade_dates(base, ms))
v = []
for days in VOL_WINDOWS:
    for tg in VOL_TARGETS:
        v.append({"days": days, "target": tg, **stats(to_trade_dates(vol_scaled(base, prices, tg, days), ms))})
vg = pd.DataFrame(v)
ok = vg[(vg["MaxDD %"] >= RISK_MAX_DD)]
vbest = ok["Sharpe"].max()
vp = ok[ok["Sharpe"] >= vbest - 0.05]
row_days = vp.groupby("days")["Sharpe"].mean().idxmax()
tgs = sorted(vp[vp["days"] == row_days]["target"])
tg = tgs[(len(tgs) - 1) // 2]
print(f"\n=== strategy 6 on the new 5 (new 5 training: {base_st}) ===\n{vg.to_string(index=False)}")
print(f"-> {row_days} days, target {tg:.0%}")

pd.Series({"stocks": share, "how": how, "pool": pname, "picks": n, "vol days": row_days, "vol target": tg}).to_csv(OUT / "search_v2_pick.csv")
(OUT / "search_v2.md").write_text(
    "# Strategy 5 and 6, second search (training 2008-2018 only)\n\n"
    "Generated by `strategies/hedged_60_40/search_v2.py`. Rules in `config.py` (second search), written before running. "
    "0.1% cost, Sharpe over cash. 'fixed mix' = the same share in SPY, the rest in IEF, never traded.\n\n"
    f"{grid.to_markdown(index=False)}\n\nPick: **{share:.0%} stocks, {how}, {pname}, top {n}**.\n\n"
    f"## Each hedge on training\n\n{prof.to_markdown()}\n\n## Strategy 6 on the new 5\n\n{vg.to_markdown(index=False)}\n\n"
    f"Pick: **{row_days} days, target {tg:.0%}**.\n")
print("saved reports/hedged_60_40/search_v2.md")
