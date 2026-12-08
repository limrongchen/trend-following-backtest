# stock momentum long/short on 100 years: long the winner decile, short the loser decile (Ken French's sorts,
# built from every listed US stock at the time, dead ones too). rules locked in config.py before downloading.
# a long/short costs nothing to set up, so total return = cash (risk-free) + winners - losers
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, NullFormatter

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT))
from config import FRENCH_MOM_FILE, FRENCH_FACTORS_FILE, MOM_VOL_TARGETS, MOM_VOL_MONTHS

OUT = ROOT / "reports" / "stock_momentum"
OUT.mkdir(parents=True, exist_ok=True)
dec = pd.read_csv(ROOT / FRENCH_MOM_FILE, index_col=0, parse_dates=True)
ff = pd.read_csv(ROOT / FRENCH_FACTORS_FILE, index_col=0, parse_dates=True)
data = dec.join(ff, how="inner")
rf = data["RF"]
ls = data["Hi PRIOR"] - data["Lo PRIOR"]          # the long/short return on top of cash
market_ex = data["Mkt-RF"]
TRAIN = ("1927-01-01", "1975-12-31")
TEST = ("1976-01-01", None)


def scaled(target, months):
    # scale this month by the L/S volatility of the PREVIOUS `months` months (no look-ahead)
    vol = ls.rolling(months).std().shift(1) * np.sqrt(12)
    return (ls * (target / vol).clip(upper=1.0)).dropna()


def stats(ex, start=None, end=None):
    ex = ex.loc[start:end]
    eq = (1 + ex + rf.reindex(ex.index)).cumprod()
    years = len(ex) / 12
    return {"Sharpe": round(ex.mean() / ex.std() * np.sqrt(12), 2),
            "CAGR %": round((eq.iloc[-1] ** (1 / years) - 1) * 100, 1),
            "Vol %": round(ex.std() * np.sqrt(12) * 100, 1),
            "MaxDD %": round((eq / eq.cummax() - 1).min() * 100, 1),
            "Worst month %": round(ex.min() * 100, 1)}


# 1. plain long/short, whole period and by era
start = scaled(MOM_VOL_TARGETS[0], max(MOM_VOL_MONTHS)).index[0]          # same start for every version
plain = ls.loc[start:]
mkt = market_ex.loc[start:]
whole = pd.DataFrame({"Long/short (winners - losers)": stats(plain), "US stock market": stats(mkt)}).T
corr = round(plain.corr(mkt), 2)
beta = round(plain.cov(mkt) / mkt.var(), 2)
print(f"=== 1. Whole period {start:%b %Y} to {plain.index[-1]:%b %Y} ===\n{whole.to_string()}")
print(f"correlation with the market {corr}, beta {beta}")

blocks = []
for a in range(1928, 2027, 20):
    s, e = f"{a}-01-01", f"{min(a + 19, 2026)}-12-31"
    blocks.append({"years": f"{a}-{min(a + 19, 2026)}", "Sharpe L/S": stats(plain, s, e)["Sharpe"],
                   "Sharpe market": stats(mkt, s, e)["Sharpe"], "MaxDD L/S %": stats(plain, s, e)["MaxDD %"]})
blocks = pd.DataFrame(blocks)
print(f"\n=== Every 20 years ===\n{blocks.to_string(index=False)}")

# momentum crashes: the worst calendar years for the long/short
yearly = (1 + plain).groupby(plain.index.year).prod().sub(1).mul(100).round(1)
mkt_year = (1 + mkt).groupby(mkt.index.year).prod().sub(1).mul(100).round(1)
crashes = pd.DataFrame({"L/S %": yearly, "market %": mkt_year}).nsmallest(5, "L/S %")
print(f"\n=== Worst 5 years for the long/short ===\n{crashes.to_string()}")

# 2. volatility scaling: pick on 1927-1975, test on 1976-2026
grid = []
for months in MOM_VOL_MONTHS:
    for target in MOM_VOL_TARGETS:
        grid.append({"vol months": months, "target %": int(target * 100),
                     **stats(scaled(target, months).loc[start:], *TRAIN)})
grid = pd.DataFrame(grid)
plain_train = stats(plain, *TRAIN)
print(f"\n=== 2. Volatility scaling, training 1927-1975 ===\n{grid.to_string(index=False)}")
print(f"plain L/S on training: {plain_train}")
best = grid["Sharpe"].max()
plateau = grid[grid["Sharpe"] >= best - 0.05]
# middle of the plateau: take the most common window in it, then the middle target of that window
m = plateau["vol months"].mode().iloc[0]
targets = sorted(plateau[plateau["vol months"] == m]["target %"])
t = targets[(len(targets) - 1) // 2]
go = grid[(grid["vol months"] == m) & (grid["target %"] == t)]["Sharpe"].iloc[0] > plain_train["Sharpe"]
print(f"plateau: {list(zip(plateau['vol months'], plateau['target %']))} -> pick {m} months, {t}%. beats plain L/S on training: {go}")

test = None
if go:
    picked = scaled(t / 100, m).loc[start:]
    test = pd.DataFrame({"L/S + vol scaling": stats(picked, *TEST), "Long/short": stats(plain, *TEST),
                         "US stock market": stats(mkt, *TEST)}).T
    print(f"\n=== Test 1976-2026 (run once) ===\n{test.to_string()}")
    yearly_s = (1 + picked).groupby(picked.index.year).prod().sub(1).mul(100).round(1)
    crashes["L/S + vol scaling %"] = yearly_s.reindex(crashes.index)
    print(f"\n=== Worst years again, with vol scaling ===\n{crashes.to_string()}")

# ---- report and chart ----
picked = scaled(t / 100, m).loc[start:]
blocks["Sharpe L/S + vol scaling"] = [stats(picked, f"{a}-01-01", f"{min(a + 19, 2026)}-12-31")["Sharpe"]
                                      for a in range(1928, 2027, 20)]
blocks["MaxDD L/S + vol scaling %"] = [stats(picked, f"{a}-01-01", f"{min(a + 19, 2026)}-12-31")["MaxDD %"]
                                       for a in range(1928, 2027, 20)]
whole.loc["L/S + vol scaling"] = stats(picked)
print(f"\n=== Every 20 years, with vol scaling ===\n{blocks.to_string(index=False)}")
print(f"\n=== Whole period with vol scaling ===\n{whole.to_string()}")
md = ["# Stock momentum long/short, 1928-2026\n",
      "Generated by `strategies/stock_momentum/long_short.py`. Ken French's 10 portfolios sorted on prior 2-12 month "
      "return (value-weighted, every listed US stock). Long the top decile, short the bottom one. Before trading costs.\n",
      f"## Whole period\n\n{whole.to_markdown()}\n\nCorrelation of the plain L/S with the market: {corr}, beta {beta}.\n",
      f"## Every 20 years\n\n{blocks.to_markdown(index=False)}\n",
      f"## Volatility scaling, training 1927-1975\n\n{grid.to_markdown(index=False)}\n\n"
      f"Plain L/S on training: Sharpe {plain_train['Sharpe']}. Plateau (within 0.05 of best): "
      f"{list(zip(plateau['vol months'], plateau['target %']))}. Picked {m} months, {t}%.\n"]
if test is not None:
    md.append(f"## Test 1976-2026 (run once)\n\n{test.to_markdown()}\n")
md.append(f"## Worst 5 years for the plain L/S\n\n{crashes.to_markdown()}\n")
(OUT / "results.md").write_text("\n".join(md))

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 6.8), sharex=True, gridspec_kw={"height_ratios": [3, 1.3]})
for ex, name, color, lw in [(picked, f"L/S + vol scaling ({m} months, {t}%)", "#DC2626", 2),
                            (plain, "Long/short, winners minus losers", "#FCA5A5", 1.3),
                            (mkt, "US stock market", "#94A3B8", 1.3)]:
    eq = (1 + ex + rf.reindex(ex.index)).cumprod()
    st = stats(ex)
    ax1.plot(eq.index, eq, color=color, lw=lw, label=f"{name}   (Sharpe {st['Sharpe']:.2f}, worst drop {st['MaxDD %']:.0f}%)")
    ax2.plot(eq.index, (eq / eq.cummax() - 1) * 100, color=color, lw=1)
for ax in (ax1, ax2):
    ax.axvspan(pd.Timestamp(TEST[0]), plain.index[-1], color="#94A3B8", alpha=0.08)
    ax.grid(alpha=0.3)
ax1.set_yscale("log")
ax1.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v:,.0f}"))
ax1.yaxis.set_minor_formatter(NullFormatter())
ax1.set_title("Stock momentum long/short, 1928-2026: volatility scaling removes most of the crashes",
              loc="left", fontweight="bold", pad=18)
ax1.text(0, 1.01, "Value of $1, log scale. Shaded = test (1976-2026), settings picked on 1927-1975. Before trading costs.",
         transform=ax1.transAxes, fontsize=8.5, color="#475569")
ax1.legend(frameon=False, loc="upper left", fontsize=9)
ax2.set_ylabel("Drawdown (%)")
fig.tight_layout()
fig.savefig(OUT / "long_short.png", dpi=150)
plt.close(fig)
print("Saved reports/stock_momentum/results.md and long_short.png")

# ---- same periods as strategy 1: pick on Jun 2008 - Dec 2018, test Jan 2019 onwards ----
# same grid and the same rule (middle of the plateau, must beat 7A on training)
TRAIN1 = ("2008-06-01", "2018-12-31")
TEST1 = ("2019-01-01", None)
grid1 = []
for months in MOM_VOL_MONTHS:
    for target in MOM_VOL_TARGETS:
        grid1.append({"vol months": months, "target %": int(target * 100), **stats(scaled(target, months), *TRAIN1)})
grid1 = pd.DataFrame(grid1)
plain_train1 = stats(plain, *TRAIN1)
print(f"\n=== Same periods as strategy 1: training Jun 2008 - Dec 2018 ===\n{grid1.to_string(index=False)}")
print(f"plain L/S (7A) on this training: {plain_train1}")
best1 = grid1["Sharpe"].max()
plateau1 = grid1[grid1["Sharpe"] >= best1 - 0.05]
m1 = plateau1["vol months"].mode().iloc[0]
targets1 = sorted(plateau1[plateau1["vol months"] == m1]["target %"])
t1 = targets1[(len(targets1) - 1) // 2]
go1 = grid1[(grid1["vol months"] == m1) & (grid1["target %"] == t1)]["Sharpe"].iloc[0] > plain_train1["Sharpe"]
print(f"plateau: {list(zip(plateau1['vol months'], plateau1['target %']))} -> pick {m1} months, {t1}%. beats 7A on training: {go1}")
same = pd.DataFrame({"7A. Long/short": stats(plain, *TEST1), "US stock market": stats(mkt, *TEST1)}).T
if go1:
    same.loc[f"7B. + vol scaling ({m1} months, {t1}%)"] = stats(scaled(t1 / 100, m1), *TEST1)
print(f"\n=== Test Jan 2019 - Sep 2026 (run once) ===\n{same.to_string()}")
with open(OUT / "results.md", "a") as f:
    f.write(f"\n## Same periods as strategy 1\n\nTraining Jun 2008 - Dec 2018:\n\n{grid1.to_markdown(index=False)}\n\n"
            f"7A on this training: Sharpe {plain_train1['Sharpe']}, max drawdown {plain_train1['MaxDD %']}%. "
            f"Plateau: {list(zip(plateau1['vol months'], plateau1['target %']))}. Picked {m1} months, {t1}%.\n\n"
            f"Test Jan 2019 - Sep 2026 (run once):\n\n{same.to_markdown()}\n")

# ---- page tables in the same layout as my other strategies (same split as strategy 1) ----
s7b = scaled(t1 / 100, m1)
v = {"7B. + vol scaling": s7b, "7A. Long/short": plain, "US stock market": mkt}
tt = {p: pd.DataFrame({k: stats(x, *rng) for k, x in v.items()}).T for p, rng in
      {"Training Jun 2008 - Dec 2018": TRAIN1, "Test Jan 2019 - Sep 2026": TEST1}.items()}
yr = pd.DataFrame({k: ((1 + x + rf.reindex(x.index)).loc[TEST1[0]:].groupby(lambda d: d.year).prod() - 1) * 100 for k, x in v.items()}).round(1)
# key events, by whole months (French's data is monthly), same events as the other strategies
EV = {"2008 crash (Sep 08 to Feb 09)": ("2008-09", "2009-02"), "2009 rebound (Mar to Dec 09)": ("2009-03", "2009-12"),
      "2015-16 choppy market (Jun 15 to Jan 16)": ("2015-06", "2016-01"), "COVID crash (Feb to Mar 20)": ("2020-02", "2020-03"),
      "2022 inflation year": ("2022-01", "2022-12"), "2023 AI rally": ("2023-01", "2023-12")}
ev = pd.DataFrame({k: {e: round(((1 + x + rf.reindex(x.index)).loc[a:b].prod() - 1) * 100, 1) for e, (a, b) in EV.items()}
                   for k, x in v.items()})
print(f"\n=== same split, page tables ===\n" + "\n\n".join(f"{p}\n{t.to_string()}" for p, t in tt.items())
      + f"\n\nyearly (test)\n{yr.to_string()}\n\nkey events\n{ev.to_string()}")
with open(OUT / "results.md", "a") as f:
    f.write("\n## Same split: training vs test\n\n" + "\n\n".join(f"{p}\n\n{t.to_markdown()}" for p, t in tt.items())
            + f"\n\n## Test period, yearly returns (%)\n\n{yr.to_markdown()}\n\n## Key events (%), whole months\n\n{ev.to_markdown()}\n")

# chart: test period, $100 at the start, value on top and drawdown below (like the other strategy pages)
fig, (a1, a2) = plt.subplots(2, 1, figsize=(11, 7), sharex=True, gridspec_kw={"height_ratios": [3, 1.3]})
for (k, x), c, lw, sty in zip(v.items(), ["#999933", "#999933", "#94A3B8"], [2.0, 1.6, 1.6], ["--", "-", "-"]):
    x = x.loc[TEST1[0]:]
    eq = 100 * (1 + x + rf.reindex(x.index)).cumprod()
    eq = pd.concat([pd.Series([100.0], index=[pd.Timestamp("2018-12-31")]), eq])
    s = tt["Test Jan 2019 - Sep 2026"].loc[k]
    a1.plot(eq.index, eq, color=c, lw=lw, ls=sty, label=f"{k}   (Sharpe {s['Sharpe']:.2f}, worst drop {s['MaxDD %']:.0f}%)")
    a2.plot(eq.index, (eq / eq.cummax() - 1) * 100, color=c, lw=1.1, ls=sty)
a1.set_yscale("log")
a1.set_yticks([40, 60, 100, 150, 200, 300])
a1.yaxis.set_major_formatter(FuncFormatter(lambda val, _: f"${val:,.0f}"))
a1.yaxis.set_minor_formatter(NullFormatter())
a1.set_ylabel("Value of $100 (log scale)")
a1.set_title("Stock momentum long/short, test period (2019 to 2026)", loc="left", fontweight="bold", fontsize=13, pad=22)
a1.text(0, 1.02, "Monthly, before trading costs. Settings picked on Jun 2008 to Dec 2018. Grey = US stock market.",
        transform=a1.transAxes, fontsize=9, color="#475569")
a1.legend(loc="upper left", frameon=False)
a2.set_ylabel("Drawdown (%)")
for ax in (a1, a2):
    ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(OUT / "test_period.png", dpi=150)
plt.close(fig)
print("Saved reports/stock_momentum/test_period.png")
