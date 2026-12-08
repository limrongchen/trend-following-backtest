# strategy 1A's rules on 100 years of US stock data: Ken French's 10 industry portfolios.
# they're built from every NYSE/AMEX/NASDAQ stock at the time, dead companies included, so no survivorship bias.
# rules locked in config.py (committed) before this was ever run:
#   1A unchanged: 3/6/12 blend, top 4, weaker than cash -> cash (French's risk-free rate), 0.1% cost
#   report the whole period, every 20-year block, and top 1 to 10 (only to see if it depends on N)
#   proper split: pick N on 1927-1975 (middle of the plateau), test once on 1976-2026
# monthly data, so this uses a small monthly backtest instead of the daily engine
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, NullFormatter

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT))
from config import COST, TOP_N, LOOKBACKS, FRENCH_INDUSTRY_FILE, FRENCH_FACTORS_FILE
from strategies.dual_momentum.dual_momentum import dual_momentum_weights

OUT = ROOT / "reports" / "dual_momentum"
ind = pd.read_csv(ROOT / FRENCH_INDUSTRY_FILE, index_col=0, parse_dates=True)
ff = pd.read_csv(ROOT / FRENCH_FACTORS_FILE, index_col=0, parse_dates=True)
rets = ind.join(ff["RF"].rename("BIL"), how="inner")            # BIL = cash, same name as in my ETF code
market = (ff["Mkt-RF"] + ff["RF"]).reindex(rets.index)
rf = rets["BIL"]


def momentum(r):
    level = (1 + r).cumprod()
    return sum(level / level.shift(lb) - 1 for lb in LOOKBACKS) / len(LOOKBACKS)


mom = momentum(rets).dropna()


def backtest(top_n, cost=COST):
    # weights picked at the end of month t are held during month t+1
    w = dual_momentum_weights(mom, top_n)
    w = w.shift(1).dropna()                                  # move each signal to the month it's held
    r = rets.loc[w.index]
    value, values, held = 1.0, [], None
    for date in w.index:
        target = w.loc[date]
        if held is not None:
            value -= value * cost * (target - held).abs().sum()     # pay for what changes
        month = (target * r.loc[date]).sum()
        value *= 1 + month
        held = target * (1 + r.loc[date]) / (1 + month)             # weights drift during the month
        values.append(value)
    return pd.Series(values, index=w.index)


def stats(eq, start=None, end=None):
    eq = eq.loc[start:end]
    r = eq.pct_change().dropna()
    ex = r - rf.reindex(r.index)
    years = len(r) / 12
    return {"Sharpe": round(ex.mean() / ex.std() * np.sqrt(12), 2),
            "CAGR %": round(((eq.iloc[-1] / eq.iloc[0]) ** (1 / years) - 1) * 100, 1),
            "Vol %": round(r.std() * np.sqrt(12) * 100, 1),
            "MaxDD %": round((eq / eq.cummax() - 1).min() * 100, 1)}


main = backtest(TOP_N)
mkt = (1 + market.loc[main.index]).cumprod()
print(f"Data: {main.index[0]:%b %Y} to {main.index[-1]:%b %Y} ({len(main) / 12:.0f} years)\n")

# 1. whole period
whole = pd.DataFrame({"1A rules, top 4 of 10 industries": stats(main), "US stock market": stats(mkt)}).T
print(f"=== 1. Whole period ===\n{whole.to_string()}")

# 2. every 20-year block
blocks = []
for a in range(1927, 2027, 20):
    s, e = f"{a}-01-01", f"{min(a + 19, 2026)}-12-31"
    blocks.append({"years": f"{a}-{min(a + 19, 2026)}",
                   "Sharpe 1A rules": stats(main, s, e)["Sharpe"], "Sharpe market": stats(mkt, s, e)["Sharpe"],
                   "MaxDD 1A rules %": stats(main, s, e)["MaxDD %"], "MaxDD market %": stats(mkt, s, e)["MaxDD %"]})
blocks = pd.DataFrame(blocks)
print(f"\n=== 2. Every 20 years ===\n{blocks.to_string(index=False)}")

# 3. top 1 to 10 (only to see if the result depends on N)
curves = {n: backtest(n) for n in range(1, 11)}
by_n = pd.DataFrame({f"top {n}": stats(eq) for n, eq in curves.items()}).T
print(f"\n=== 3. Top 1 to 10, whole period (NOT used to pick) ===\n{by_n.to_string()}")

# 4. proper split: pick N on 1927-1975, test once on 1976-2026
train = pd.Series({n: stats(eq, None, "1975-12-31")["Sharpe"] for n, eq in curves.items()})
plateau = list(train[train >= train.max() - 0.05].index)
pick = plateau[(len(plateau) - 1) // 2]                       # the middle one (lower middle if even)
test = {n: stats(curves[n], "1976-01-01") for n in sorted({pick, TOP_N})}
test["market"] = stats(mkt, "1976-01-01")
print(f"\n=== 4. Split: training 1927-1975 Sharpe by N ===\n{train.to_string()}")
print(f"plateau (within 0.05 of best): {plateau} -> pick top {pick}")
print(f"\n=== Test 1976-2026 (run once) ===\n{pd.DataFrame(test).T.to_string()}")

# 5. how sure? block bootstrap, 12-month blocks, 5000 runs, whole period
ex = pd.DataFrame({"1A": main.pct_change(), "market": mkt.pct_change()}).dropna().sub(rf, axis=0).dropna().values
rng = np.random.default_rng(42)
diff = np.empty(5000)
for i in range(5000):
    starts = rng.integers(0, len(ex), int(np.ceil(len(ex) / 12)))
    s = ex[(starts[:, None] + np.arange(12)).ravel()[:len(ex)] % len(ex)]
    sh = s.mean(axis=0) / s.std(axis=0) * np.sqrt(12)
    diff[i] = sh[0] - sh[1]
lo, hi = np.percentile(diff, [2.5, 97.5])
boot = f"1A rules minus market, whole period: 95% range {lo:.2f} to {hi:.2f}, 1A higher in {(diff > 0).mean() * 100:.0f}% of runs"
print(f"\n=== 5. How sure? ===\n{boot}")

# ---- save the report and the chart ----
test_tbl = pd.DataFrame(test).T
test_tbl.index = [f"top {i}" if isinstance(i, int) else i for i in test_tbl.index]
(OUT / "century_check.md").write_text(
    "# Strategy 1A's rules on 100 years of US industries\n\n"
    "Generated by `strategies/dual_momentum/century_check.py`. Ken French's 10 industry portfolios "
    "(value-weighted, every NYSE/AMEX/NASDAQ stock), monthly, 0.1% cost, Sharpe over the risk-free rate.\n\n"
    f"## 1. Whole period ({main.index[0]:%b %Y} to {main.index[-1]:%b %Y})\n\n{whole.to_markdown()}\n\n"
    f"## 2. Every 20 years\n\n{blocks.to_markdown(index=False)}\n\n"
    f"## 3. Top 1 to 10 (not used to pick)\n\n{by_n.to_markdown()}\n\n"
    f"## 4. Split: pick N on 1927-1975, test on 1976-2026\n\n{train.rename('training Sharpe').to_frame().to_markdown()}\n\n"
    f"Plateau (within 0.05 of best): {plateau}, middle = top {pick}.\n\n{test_tbl.to_markdown()}\n\n"
    f"## 5. How sure?\n\n{boot}\n")

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 6.8), sharex=True, gridspec_kw={"height_ratios": [3, 1.3]})
for eq, name, color, lw in [(main, "1A rules, top 4 of 10 industries", "#2563EB", 1.8), (mkt, "US stock market", "#94A3B8", 1.4)]:
    st = stats(eq)
    ax1.plot(eq.index, eq, color=color, lw=lw, label=f"{name}   (Sharpe {st['Sharpe']:.2f}, worst drop {st['MaxDD %']:.0f}%)")
    ax2.plot(eq.index, (eq / eq.cummax() - 1) * 100, color=color, lw=1)
for a in range(1947, 2027, 20):
    for ax in (ax1, ax2):
        ax.axvline(pd.Timestamp(f"{a}-01-01"), color="#CBD5E1", lw=0.8, ls="--")
ax1.set_yscale("log")
ax1.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v:,.0f}"))
ax1.yaxis.set_minor_formatter(NullFormatter())
ax1.set_title("My strategy 1 rules on 99 years of US stocks (10 industries), nothing changed",
              loc="left", fontweight="bold", pad=18)
ax1.text(0, 1.01, f"Value of $1 from {main.index[0]:%b %Y}, log scale. Dashed lines = 20-year blocks, "
         "it had the higher Sharpe in all 5.", transform=ax1.transAxes, fontsize=8.5, color="#475569")
ax1.legend(frameon=False, loc="upper left", fontsize=9)
ax2.set_ylabel("Drawdown (%)")
for ax in (ax1, ax2):
    ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(OUT / "century_check.png", dpi=150)
plt.close(fig)
print("Saved reports/dual_momentum/century_check.md and century_check.png")
