# strategy 5/6 second search: check the pick on data it wasn't picked on.
# older = stand-in funds Nov 1992 - May 2008 (never used for choosing). training is where it was picked.
# test 2019-2026 is shown too, but I had seen it before writing the search, so it's not a clean test.
# compared with the old 5 and 6, and with a fixed mix of the same stock share (never traded)
import sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT))
sys.path.append(str(ROOT / "backtest"))
from config import (COST, LOOKBACKS, LONG_DATA_FILE, HEDGE2_DATA_FILE, HEDGE_CORR_DAYS, HEDGE_ASSETS,
                    HEDGE_STOCK_SHARE, HEDGE_PICKS, VOL_TARGET, VOL_DAYS, TEST_START, DATA_END)
from metrics import daily_returns, cagr, sharpe, max_drawdown
from engine import run_backtest
from trade_dates import to_trade_dates
from strategies.dual_momentum.dual_momentum import blended_momentum
from strategies.vol_scaled_60_40.vol_scaling import vol_scaled

OUT = ROOT / "reports" / "hedged_60_40"
pick = pd.read_csv(OUT / "search_v2_pick.csv", index_col=0).iloc[:, 0]
SHARE, HOW, N = float(pick["stocks"]), pick["how"], int(pick["picks"])
VDAYS, VTG = int(pick["vol days"]), float(pick["vol target"])
POOL = HEDGE_ASSETS if pick["pool"] == "original 4" else HEDGE_ASSETS + ["TIP", "SHY", "UUP"]
PERIODS = {"Older 1992-2008": ("1992-11-01", "2008-05-31"), "Training 2008-2018": ("2008-06-01", "2018-12-31"),
           "Test 2019-2026": (TEST_START, DATA_END)}


def idx(r):
    return 100 * (1 + r.fillna(0)).cumprod()


# stand-ins (same as reports/proof_checks.py) up to May 2008, real ETFs after
raw = pd.read_csv(ROOT / LONG_DATA_FILE, index_col=0, parse_dates=True).ffill(limit=5)
efa = 0.5 * raw["VEURX"].pct_change(fill_method=None) + 0.5 * raw["VPACX"].pct_change(fill_method=None)
old = pd.DataFrame({"SPY": raw["VFINX"], "TLT": raw["VUSTX"], "IEF": raw["VFITX"], "GLD": raw["GC=F"],
                    "DBC": raw["^SPGSCI"], "TIP": raw["VIPSX"], "SHY": raw["VFISX"], "UUP": raw["DX-Y.NYB"],
                    "BIL": idx(raw["^IRX"].shift(1) / 100 / 252)})
new = pd.read_csv(ROOT / HEDGE2_DATA_FILE, index_col=0, parse_dates=True)
# join: stand-in returns until May 2008, ETF returns from Jun 2008, as one price series per asset
r = pd.concat([old.pct_change(fill_method=None).loc[:"2008-05-31"], new[old.columns].pct_change(fill_method=None).loc["2008-06-01":DATA_END]])
prices = idx(r).where(r.notna().cummax())
ms = prices.groupby(prices.index.to_period("M")).head(1).index
bil = prices["BIL"].pct_change()
mom = blended_momentum(prices, LOOKBACKS)
daily = prices.pct_change(fill_method=None)


def hedge(share, pool, n, how):
    # 60/40-style: `share` in SPY, the rest in n hedges. an asset with no data yet is skipped, empty slots = cash
    rows = {}
    for d in prices.resample("ME").last().index:
        if d not in mom.index or pd.isna(mom.loc[d, "BIL"]):
            continue
        w = dict.fromkeys(["SPY"] + pool + ["BIL"], 0.0)
        w["SPY"] = share
        part = (1 - share) / n
        if how == "momentum":
            row = mom.loc[d, pool].dropna()
            for t in row.nlargest(n).index:
                w[t if row[t] > mom.loc[d, "BIL"] else "BIL"] += part
            got = min(n, len(row))
        else:
            rec = daily.loc[:d].tail(HEDGE_CORR_DAYS)
            ok = [t for t in pool if rec[t].notna().all()]
            corr = rec[ok].corrwith(rec["SPY"])
            for t in corr.nsmallest(n).index:
                w[t] += part
            got = min(n, len(ok))
        w["BIL"] += part * (n - got)
        rows[d] = w
    return pd.DataFrame(rows).T


def stats(w, s, e, cost=COST):
    w = to_trade_dates(w, ms).loc[s:e].reindex(columns=prices.columns, fill_value=0.0)
    eq = run_backtest(prices.fillna(0).loc[w.index[0]:e] if False else prices.loc[w.index[0]:e].ffill().fillna(1.0), w, cost=cost)
    rr = daily_returns(eq).dropna()
    return {"Sharpe": round(sharpe(rr, bil), 2), "CAGR %": round(cagr(eq) * 100, 1), "MaxDD %": round(max_drawdown(eq) * 100, 1)}


me = prices.resample("ME").last().index
new5 = hedge(SHARE, POOL, N, HOW)
old5 = hedge(HEDGE_STOCK_SHARE, HEDGE_ASSETS, HEDGE_PICKS, "momentum")
plans = {
    f"New 5: {SHARE:.0%} stocks, {HOW}, top {N}": (new5, COST),
    f"New 6: new 5 + vol scaling ({VDAYS} days, {VTG:.0%})": (vol_scaled(new5, prices, VTG, VDAYS), COST),
    "Old 5: 60% stocks, momentum, top 2": (old5, COST),
    "Old 6: old 5 + vol scaling (21 days, 15%)": (vol_scaled(old5, prices, VOL_TARGET, VOL_DAYS), COST),
    f"Fixed {SHARE:.0%} SPY / {1 - SHARE:.0%} IEF": (pd.DataFrame({"SPY": SHARE, "IEF": 1 - SHARE}, index=me), 0),
    "60/40": (pd.DataFrame({"SPY": 0.6, "IEF": 0.4}, index=me), 0),
    "S&P 500": (pd.DataFrame({"SPY": 1.0}, index=me), 0),
}
tables = {}
for p, (s, e) in PERIODS.items():
    tables[p] = pd.DataFrame({k: stats(w, s, e, c) for k, (w, c) in plans.items()}).T
    print(f"\n=== {p} ===\n{tables[p].to_string()}")
sh = pd.DataFrame({p: t["Sharpe"] for p, t in tables.items()})
print(f"\n=== Sharpe, every period ===\n{sh.to_string()}")
(OUT / "check_v2.md").write_text(
    "# Strategy 5/6 second search: the pick on every period\n\nGenerated by `strategies/hedged_60_40/check_v2.py`. "
    "Older = stand-in funds (never used to choose). Test was seen before the search was written. 0.1% cost.\n\n"
    + sh.to_markdown() + "\n\n" + "\n\n".join(f"## {p}\n\n{t.to_markdown()}" for p, t in tables.items()) + "\n")
