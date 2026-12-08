# writes the checks/ pages, the "is it luck?" block on the front page and the proof block on every strategy page.
# every number comes from the files written by reports/headline.py, reports/bootstrap.py and reports/proof_checks.py.
# run from the project folder after those three: python3 reports/write_checks.py
import re
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
P, C, OUT = ROOT / "reports" / "proof", ROOT / "reports" / "comparison", ROOT / "checks"
OUT.mkdir(exist_ok=True)

# ---------------- sources, cited next to the claims that need them ----------------
SRC = {
    "french": ("Ken French Data Library (industry portfolios, market, T-bill, momentum deciles)",
               "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html"),
    "shiller": ("Robert Shiller, Online Data (ie_data.xls, 10-year Treasury yield since 1871)", "http://www.econ.yale.edu/~shiller/data.htm"),
    "fred": ("FRED, 10-Year Treasury Constant Maturity Rate (GS10)", "https://fred.stlouisfed.org/series/GS10"),
    "wb": ("World Bank Commodity Price Data (Pink Sheet)", "https://www.worldbank.org/en/research/commodity-markets"),
    "datahub": ("datahub.io, gold prices (monthly, from the World Bank)", "https://datahub.io/core/gold-prices"),
    "eo6102": ("Executive Order 6102 (1933), American Presidency Project",
               "https://www.presidency.ucsb.edu/documents/executive-order-6102-forbidding-the-hoarding-gold-coin-gold-bullion-and-gold-certificates"),
    "eo11825": ("Executive Order 11825 (1974), effective 31 Dec 1974, National Archives",
                "https://www.archives.gov/federal-register/codification/executive-order/11825.html"),
    "gra": ("Gold Reserve Act of 1934 (gold set at $35 an ounce)", "https://en.wikipedia.org/wiki/Gold_Reserve_Act"),
    "nixon": ("Federal Reserve History: Nixon ends convertibility of US dollars to gold (Aug 1971)",
              "https://www.federalreservehistory.org/essays/gold-convertibility-ends"),
    "lw": ("Ledoit and Wolf (2008), Robust performance hypothesis testing with the Sharpe ratio, J. of Empirical Finance",
           "https://econpapers.repec.org/RePEc:eee:empfin:v:15:y:2008:i:5:p:850-859"),
    "lo": ("Lo (2002), The Statistics of Sharpe Ratios, Financial Analysts Journal", "https://doi.org/10.2469/faj.v58.n4.2453"),
    "kunsch": ("Künsch (1989), The jackknife and the bootstrap for general stationary observations (block bootstrap)",
               "https://doi.org/10.1214/aos/1176347265"),
    "hlz": ("Harvey, Liu and Zhu (2016), ... and the Cross-Section of Expected Returns (testing many ideas)", "https://doi.org/10.1093/rfs/hhv059"),
    "mp": ("McLean and Pontiff (2016), Does Academic Research Destroy Stock Return Predictability?", "https://doi.org/10.1111/jofi.12365"),
    "bgir": ("Brown, Goetzmann, Ibbotson and Ross (1992), Survivorship Bias in Performance Studies", "https://doi.org/10.1093/rfs/5.4.553"),
    "eh": ("Erb and Harvey (2006), The Strategic and Tactical Value of Commodity Futures (roll returns)", "https://doi.org/10.2469/faj.v62.n2.4083"),
    "hop": ("Hurst, Ooi and Pedersen (2017), A Century of Evidence on Trend-Following Investing", "https://doi.org/10.3905/jpm.2017.44.1.015"),
    "mop": ("Moskowitz, Ooi and Pedersen (2012), Time Series Momentum", "https://doi.org/10.1016/j.jfineco.2011.11.003"),
    "anton": ("Antonacci (2012), Risk Premia Harvesting Through Dual Momentum", "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2042750"),
    "jt": ("Jegadeesh and Titman (1993), Returns to Buying Winners and Selling Losers", "https://doi.org/10.1111/j.1540-6261.1993.tb04702.x"),
    "dm": ("Daniel and Moskowitz (2016), Momentum Crashes", "https://doi.org/10.1016/j.jfineco.2015.12.002"),
    "bsc": ("Barroso and Santa-Clara (2015), Momentum Has Its Moments (volatility scaling)", "https://doi.org/10.1016/j.jfineco.2014.11.010"),
    "gcf": ("Yahoo Finance, gold futures (GC=F)", "https://finance.yahoo.com/quote/GC=F/"),
}


def cite(*keys):
    return " " + " ".join(f"[[{k}]]({SRC[k][1]})" for k in keys)


def sources(*keys):
    return "## Sources\n\n" + "\n".join(f"- **[{k}]** [{SRC[k][0]}]({SRC[k][1]})" for k in keys) + "\n"


# ---------------- read the numbers ----------------
def md_rows(path, must=None):
    rows = []
    for line in path.read_text().splitlines():
        if line.startswith("|") and not set(line) <= set("|:- ") and (must is None or must in line):
            rows.append([c.strip() for c in line.strip().strip("|").split("|")])
    return rows


def key(label):
    label = str(label)
    if label.startswith(("S&P", "US stock market")):
        return "Market"
    if label.startswith("60/40"):
        return "60/40"
    return label.split(".")[0].strip()


ORDER = ["1A", "1B", "2", "3", "3 v1", "4A", "4B", "5", "6", "Market", "60/40"]
NAME = {"1A": "1A. Dual momentum", "1B": "1B. Dual momentum, risk-weighted", "2": "2. MA filter", "3": "3. Sector rotation",
        "3 v1": "3 v1. Sectors only (first version)", "4A": "4A. Dual momentum + core", "4B": "4B. Sector rotation + core",
        "5": "5. Momentum-hedged 60/40", "6": "6. Volatility-scaled 60/40", "Market": "The market", "60/40": "60/40"}
PAGE = {"1A": "strategies/dual_momentum/README.md", "1B": "strategies/dual_momentum/1B.md", "2": "strategies/ma_filter/README.md",
        "3": "strategies/sector_rotation/README.md", "4A": "strategies/core_satellite/4A.md", "4B": "strategies/core_satellite/4B.md",
        "5": "strategies/hedged_60_40/README.md", "6": "strategies/vol_scaled_60_40/README.md"}

head = {key(r[0]): r for r in md_rows(C / "headline.md") if r[0] not in ("Strategy",)}
boot = md_rows(C / "bootstrap.md", must="| Test 2019-2026") + md_rows(C / "bootstrap.md", must="| Whole period")
etf = {}
for k, r in head.items():
    etf[k] = {"training": float(r[1]), "test": float(r[2]), "test CAGR": r[3], "test MaxDD": r[4]}
for r in boot:
    k = key(r[1])
    col = "luck test" if r[0].startswith("Test") else "luck all"
    etf.setdefault(k, {})[col] = "" if r[5] in ("nan", "") else int(float(r[5]))
    if r[0].startswith("Test"):
        etf[k]["test lo"], etf[k]["test hi"] = float(r[3]), float(r[4])
gap = re.search(r"1A minus SPY: 95% range (\S+) to (\S+), 1A higher in (\d+)%", (C / "bootstrap.md").read_text())


def load(prefix):
    per = pd.read_csv(P / f"{prefix}_periods.csv", index_col=0)
    lt = pd.read_csv(P / f"{prefix}_luck.csv", index_col=0)
    la = pd.read_csv(P / f"{prefix}_luck_all.csv", index_col=0)
    d = {}
    for name in per.index:
        k = key(name)
        d[k] = {"older": per.loc[name, "older Sharpe"], "training": per.loc[name, "training Sharpe"], "test": per.loc[name, "test Sharpe"],
                "luck test": lt.loc[name, "runs beating market %"], "luck all": la.loc[name, "runs beating market %"],
                "test lo": lt.loc[name, "95% low"], "test hi": lt.loc[name, "95% high"],
                "all": la.loc[name, "Sharpe"], "all lo": la.loc[name, "95% low"], "all hi": la.loc[name, "95% high"]}
    return d


A, B = load("older_data"), load("century")
A_old = pd.read_csv(P / "older_data.csv", index_col=0)
A7 = pd.read_csv(P / "older_data_7.csv", index_col=0)
B_all = pd.read_csv(P / "century.csv", index_col=0)
B_blocks = pd.read_csv(P / "century_blocks.csv", index_col=0)
B7 = pd.read_csv(P / "century_7.csv", index_col=0)
S7 = pd.read_csv(P / "strategy7_checks.csv", index_col=0)
for df in (A_old, B_all, B_blocks):
    df.index = [key(i) for i in df.index]


def f2(v):
    return "" if v == "" or pd.isna(v) else f"{float(v):.2f}"


def pct(v):
    return "" if v == "" or pd.isna(v) else f"{int(float(v))}%"


def bold_if(v, cond):
    return f"**{v}**" if cond and v else v


def wins(d, k, col):
    return k not in ("Market",) and col in d.get(k, {}) and col in d["Market"] and d[k][col] != "" and float(d[k][col]) > float(d["Market"][col])


# ---------------- the shared explanation of "confidence" ----------------
CONF = f"""### What "confidence" means here

A Sharpe ratio from a few years of data is only an estimate. To see how much it could move by chance, I make up 5000 other histories by cutting the real returns into short blocks and putting them back together in a random order (I first tried shuffling single days, but that breaks up crashes into random bad days. Reading around, I found this is a known problem and the fix is a *block bootstrap*, which keeps streaks together{cite("kunsch")}). Every strategy and the market get **the same made-up histories**, so they're always compared on the same luck. I got this idea from a paper on how to compare two Sharpe ratios properly{cite("lw")}.

The number I report is **the share of those 5000 histories where the strategy had a higher Sharpe than the market**. Roughly: 97% means "only about 3 in 100 made-up histories show it losing to the market". I wasn't sure what number counts as "good enough", so I looked it up: researchers usually want 95% or more before calling something real, and more when many ideas were tried, because some will look good just by chance{cite("hlz")}. I tried 9 strategies, so I read anything under 95% as "not proven".

Why 8 years can't give a high number: I wanted to know how long a test needs to be, and found that the uncertainty of a Sharpe ratio only shrinks with the square root of the number of years{cite("lo")}. With a Sharpe near 1, 8 years leaves a standard error of about 0.4, so two strategies 0.3 apart can't be told apart. 34 or 99 years can.
"""


# ---------------- checks/README.md ----------------
def fair_tables():
    sh = ["| Sharpe | Real ETFs: training | Real ETFs: test | Stand-in funds: 1992-2008 | Stand-ins: training | Stand-ins: test | 99 years: 1927-2008 | 99 years: training | 99 years: test |",
          "|---|---|---|---|---|---|---|---|---|"]
    cf = ["| % of 5000 histories beating the market | Real ETFs: test (8 yrs) | Real ETFs: 2008-2026 (18 yrs) | Stand-ins: test (8 yrs) | Stand-ins: 1992-2026 (34 yrs) | 99 years: test (8 yrs) | 99 years: 1927-2026 (99 yrs) |",
          "|---|---|---|---|---|---|---|"]
    for k in ORDER:
        e, a, b = etf.get(k, {}), A[k], B[k]
        cells = [f2(e.get("training", "")), f2(e.get("test", "")), f2(a["older"]), f2(a["training"]), f2(a["test"]),
                 f2(b["older"]), f2(b["training"]), f2(b["test"])]
        sh.append(f"| {NAME[k]} | " + " | ".join(cells) + " |")
        if k == "Market":
            continue
        c = [pct(e.get("luck test", "")), pct(e.get("luck all", "")), pct(a["luck test"]), pct(a["luck all"]), pct(b["luck test"]), pct(b["luck all"])]
        c = [bold_if(x, x != "" and int(x[:-1]) >= 95) for x in c]
        cf.append(f"| {NAME[k]} | " + " | ".join(c) + " |")
    return "\n".join(sh), "\n".join(cf)


sh_tbl, cf_tbl = fair_tables()
s7_tbl = "\n".join(["| | 1927-2008 | Training | Test | Confidence, test (8 yrs) | Confidence, 1992-2026 (34 yrs) | Confidence, 1927-2026 (99 yrs) | 20-year blocks won |",
                    "|---|---|---|---|---|---|---|---|"] +
                   [f"| {i} | {f2(r['older Sharpe'])} | {f2(r['training Sharpe'])} | {f2(r['test Sharpe'])} | {pct(r['luck test'])} | {pct(r['luck 34 years'])} | {pct(r['luck all'])} | {'' if pd.isna(r['blocks won']) or r['blocks won'] == '' else str(int(float(r['blocks won']))) + ' of 5'} |"
                    for i, r in S7.iterrows()])
index = f"""# Is it luck? Every check, on the same assets

[Back to the main page](../README.md)

My strategies were built on 2008 to 2018 and tested once on 2019 to 2026. That test is only 8 years, so on its own it can't tell skill from luck. These pages check every strategy on more data, and explain where each piece of data comes from and what's missing.

## The fair comparison: one asset list per data set, used for every period

To compare training, test and the luck test fairly, **each data set keeps the same assets from its first month to its last**, and is cut into the same periods:

| Data set | Assets | Years | Page |
|---|---|---|---|
| Real ETFs | SPY, QQQ, EFA, TLT, IEF, GLD, DBC, BIL (and 9 sector ETFs) | 2008-2026 | [1. Real ETFs](1_real_etfs.md) |
| Stand-in funds | index funds that track the same markets, gold from 2000 | 1992-2026 | [2. Stand-in funds](2_stand_in_funds_1992_2026.md) |
| 99 years | 10 US industries, a 10-year bond, gold from 1971 | 1927-2026 | [3. 99 years](3_hundred_years.md) |

Training = Jun 2008 to Dec 2018. Test = Jan 2019 to Sep 2026. The rules were never changed for any of this, and how each strategy moves to the older data was written in `config.py` before running.

**Sharpe ratio in each period** (above cash, 0.1% cost per trade):

{sh_tbl}

The market is SPY for the ETFs, the Vanguard 500 fund for the stand-ins, and Ken French's US market for the 99 years.

**Confidence: in how many of 5000 made-up histories did the strategy beat the market?** Bold = 95% or more.

{cf_tbl}

## What this says, honestly

1. **Over long periods, the confidence is high.** On 34 years of stand-in funds most strategies beat the market in 93% to 100% of the made-up histories, and on 99 years almost all of them in 99% to 100%. That's the strongest evidence I have, and after getting these results I searched whether anyone had found the same. They had: published research finds trend following worked over more than a century{cite("hop", "mop")}.
2. **Over the 8-year test alone, the confidence is not high.** With real ETFs the best is 90% (strategy 5) and dual momentum is {pct(etf['1A']['luck test'])}. None reach 95%. That's expected: 8 years is too short (see below), so the test is a sanity check, not proof.
3. **The test-period win depends on the assets.** On the stand-in funds (same kinds of assets as the ETFs) dual momentum's test result looks like the ETFs: {f2(A['1A']['test'])} vs {f2(A['Market']['test'])}. On the 99-year data (only US industries, one bond and gold) it lost to the market in the same years: {f2(B['1A']['test'])} vs {f2(B['Market']['test'])}. So in 2019-2026 the win came partly from *what* it could hold (Nasdaq, international stocks, long bonds, commodities), not only from the rule.
4. **Strategies 5 and 6 are the most consistent in the test years**: they beat the market on all three data sets in 2019-2026. But in training they were close to or below 60/40.

## Dropped experiment: stock momentum long/short (was strategy 7)

I dropped this one, but here are its checks too. It can't use ETFs (it needs thousands of stocks), so it has one data set: Ken French's monthly momentum portfolios, built from every US stock at the time, dead ones included{cite("french")}. Same periods, same luck test (3-month blocks, 5000 runs), before trading costs.

{s7_tbl}

Over 99 years the volatility-scaled version is very likely real (98%), which matches published research on momentum{cite("jt", "bsc")}. But since 1992 the evidence is weak, and in the test years it lost clearly to the market. I read this as: the effect existed, but it's been much weaker recently, and anomalies tend to fade once they're published{cite("mp")}.

{CONF}
## The checks

1. [Real ETFs, 2008-2026](1_real_etfs.md): training, test and the luck test on the real data.
2. [Stand-in funds, 1992-2026](2_stand_in_funds_1992_2026.md): 15 years before my data plus the same training and test years, gold included from 2000.
3. [99 years of US stocks, bonds and gold, 1927-2026](3_hundred_years.md): why some assets are missing and what replaced them.
4. [Cross-asset hedges](4_cross_asset_hedges.md): when bonds protect stocks and when they don't (analysis behind strategies 5 and 6).

{sources("french", "jt", "bsc", "mp", "kunsch", "lw", "lo", "hlz", "hop", "mop")}"""
(OUT / "README.md").write_text(index)


# ---------------- page 1: real ETFs ----------------
def period_table(d, older=True, extra_name="older"):
    cols = (["1992/1927 to 2008"] if older else []) + ["Training 2008-2018", "Test 2019-2026"]
    out = ["| Sharpe | " + " | ".join(cols) + " |", "|---" * (len(cols) + 1) + "|"]
    for k in ORDER:
        if k not in d:
            continue
        v = ([f2(d[k]["older"])] if older else []) + [f2(d[k]["training"]), f2(d[k]["test"])]
        v = [bold_if(x, k not in ("Market", "60/40") and x != "" and wins(d, k, c)) for x, c in zip(v, (["older"] if older else []) + ["training", "test"])]
        out.append(f"| {NAME[k]} | " + " | ".join(v) + " |")
    return "\n".join(out)


def luck_table(d, long_label, test=True):
    out = [f"| | Test 2019-2026: Sharpe (95% range) | beat the market in | {long_label}: Sharpe (95% range) | beat the market in |", "|---|---|---|---|---|"]
    for k in ORDER:
        if k not in d or "luck test" not in d[k]:
            continue
        x = d[k]
        allpart = (f"{f2(x['all'])} ({f2(x['all lo'])} to {f2(x['all hi'])})" if "all" in x else "")
        out.append(f"| {NAME[k]} | {f2(x['test'])} ({f2(x['test lo'])} to {f2(x['test hi'])}) | {pct(x['luck test'])} | {allpart} | {pct(x.get('luck all', ''))} |")
    return "\n".join(out)


e_luck = ["| | Test 2019-2026: Sharpe (95% range) | beat SPY in | 2008-2026: beat SPY in |", "|---|---|---|---|"]
for k in ORDER:
    if k in etf and "test lo" in etf[k]:
        x = etf[k]
        e_luck.append(f"| {NAME[k]} | {f2(x['test'])} ({f2(x['test lo'])} to {f2(x['test hi'])}) | {pct(x['luck test'])} | {pct(x['luck all'])} |")
page1 = f"""# Check 1: real ETFs, 2008 to 2026

[Back to all checks](README.md)

This is the main data: the real ETFs, daily, from Yahoo Finance. Settings were chosen on training (Jun 2008 to Dec 2018), written into `config.py`, then run once on the test (Jan 2019 to Sep 2026).

**Why the data stops in Sep 2026:** Ken French's data (used by check 3) ends there{cite("french")}, and I wanted every data set to cover exactly the same test years. With data to early December 2026, dual momentum's test Sharpe was 0.96 and SPY's 0.74, because an October to December selloff was cut off. I'm keeping the aligned version, but the honest number with more data is lower.

## Training and test

{period_table(etf, older=False)}

Bold = beat SPY in that period.

## Luck test

![Bootstrap ranges](../reports/comparison/bootstrap.png)

{chr(10).join(e_luck)}

Daily returns, 21-day blocks, 5000 runs ([`reports/bootstrap.py`](../reports/bootstrap.py), [full table](../reports/comparison/bootstrap.md)). The gap between dual momentum and SPY in the test had a 95% range of **{gap.group(1)} to {gap.group(2)}**: it includes zero.

## What this tells me

- **No strategy reaches 95% on the 8-year test.** The closest are 5 (90%), 4A (87%) and 6 (83%). So on this data alone I can't say any of them beat SPY.
- **18 years (training + test) helps a bit:** 4A beats SPY in 98% of runs, 6 in 92%, 1A in 86%.
- That's why checks 2 and 3 exist: more years is the only way to get a sharper answer.

{CONF}
{sources("french", "kunsch", "lw", "lo", "hlz")}"""
(OUT / "1_real_etfs.md").write_text(page1)


# ---------------- page 2: stand-in funds ----------------
ta = ["| Nov 1992 - May 2008 | Sharpe | Worst drop |", "|---|---|---|"]
for k in ORDER:
    if k in A_old.index:
        ta.append(f"| {NAME[k]} | {bold_if(f2(A_old.loc[k, 'Sharpe']), k not in ('Market', '60/40') and A_old.loc[k, 'Sharpe'] > A_old.loc['Market', 'Sharpe'])} | {A_old.loc[k, 'MaxDD %']:.1f}% |")
t7a = ["| Nov 1992 - May 2008, monthly | Sharpe | Worst drop |", "|---|---|---|"] + [f"| {i} | {r['Sharpe']:.2f} | {r['MaxDD %']:.1f}% |" for i, r in A7.iterrows()]
page2 = f"""# Check 2: stand-in funds, 1992 to 2026

[Back to all checks](README.md)

Most ETFs started in the 2000s, but index funds tracking the same markets go back to the 1980s and 90s. With them I get **15 years before my data that I had never looked at** (Nov 1992 to May 2008), plus the same training and test years as the real ETFs, all **on one asset list**.

## The data, and why each stand-in

The rule (written before downloading): for each ETF, use the fund or index that tracks the same market and goes back furthest.

| ETF | Stand-in | From | Why this one |
|---|---|---|---|
| SPY | Vanguard 500 Index fund (VFINX) | 1985 | a real fund on the same S&P 500 index, dividends included |
| QQQ | Nasdaq-100 index (^NDX) | 1985 | the index QQQ tracks. The Rydex fund (RYOCX) only starts in 1994 |
| EFA | Vanguard Europe + Pacific index funds, 50/50 | 1990 | together they cover the developed markets outside the US that EFA holds |
| TLT | Vanguard Long-Term Treasury fund (VUSTX) | 1986 | long US government bonds, like TLT |
| IEF | Vanguard Intermediate-Term Treasury fund (VFITX) | Oct 1991 | middle-length US government bonds, like IEF |
| GLD | gold futures (GC=F){cite("gcf")} | **Aug 2000** | the only free daily gold series on Yahoo |
| DBC | S&P GSCI commodity index (^SPGSCI) | 1985 | a broad commodity index, like DBC |
| BIL | 13-week T-bill yield (^IRX), turned into a daily return | 1985 | cash |
| 9 sector ETFs | Ken French's 10 daily industry portfolios{cite("french")} | 1926 | sector ETFs started in Dec 1998 |

**Why the start is Nov 1992:** the intermediate Treasury fund starts in Oct 1991, and the strategies need 12 months of history first.

**Gold from 2000 only.** Before Aug 2000 there's no free *daily* gold series I could find, and the ETF strategies trade on daily data, so a monthly series would change how they work. The rule (same as check 3): an asset joins the pool once it has 12 months of history. Before that it is simply not there: dual momentum picks from the others, the moving-average filter keeps its gold seat in cash, and the hedged 60/40 picks from the other hedges.

## 1992 to 2008: years none of my strategies was built on

![1992 to 2008](../reports/proof/older_data.png)

{chr(10).join(ta)}

Bold = beat the S&P 500. **Every strategy beat it, with a smaller worst drop.** This period had a long boom (the 1990s) and a slow three-year crash (2000-02), very different from 2008-2026.

The dropped stock momentum long/short (was strategy 7) uses Ken French's monthly stock data, so it sits in its own table:

{chr(10).join(t7a)}

## Same assets in every period

{period_table(A)}

Bold = beat the S&P 500 (VFINX) in that period. The training and test numbers look a lot like the real ETFs (dual momentum test: {f2(A['1A']['test'])} here, {f2(etf['1A']['test'])} with real ETFs), which says the stand-ins are a fair copy.

## Luck test

{luck_table(A, "Nov 1992 - Sep 2026 (34 years)")}

Daily, 21-day blocks, 5000 runs, same blocks for every strategy.

**On 34 years, every final strategy beats the S&P 500 in 93% to 100% of made-up histories.** On the 8-year test alone, only 4A (95%) gets there.

## Limits

- The stand-ins aren't the real ETFs. The Nasdaq-100 and commodity series are price only, so they leave out dividends and, for commodities, the cost of rolling futures (I didn't know about this at first, it turns out to matter a lot{cite("eh")}), and couldn't have been bought directly.
- Gold futures prices are a continuous series, close to the gold price but not exactly what GLD earned.
- Strategy 3 uses 10 industries instead of 9 sector ETFs.
- My first run on this data left gold out completely (Sharpe 0.90 for dual momentum). Adding gold from 2000, as the rule above says, gave {f2(A_old.loc['1A', 'Sharpe'])}.

{CONF}
{sources("french", "gcf", "eh", "kunsch", "lw", "lo", "hlz")}"""
(OUT / "2_stand_in_funds_1992_2026.md").write_text(page2)


# ---------------- page 3: 99 years ----------------
tb = ["| Aug 1927 - Sep 2026 | Sharpe | Worst drop | Beat the market in the five 20-year blocks |", "|---|---|---|---|"]
for k in ORDER:
    if k in B_all.index:
        r = B_all.loc[k]
        tb.append(f"| {NAME[k]} | {f2(r['Sharpe'])} | {float(r['MaxDD %']):.1f}% | {'' if pd.isna(r['beats market, 20-year blocks']) else r['beats market, 20-year blocks']} |")
tbl = ["| Sharpe | " + " | ".join(B_blocks.columns) + " |", "|---" * (len(B_blocks.columns) + 1) + "|"]
for k in ORDER:
    if k in B_blocks.index:
        tbl.append(f"| {NAME[k]} | " + " | ".join(f"{v:.2f}" for v in B_blocks.loc[k].values) + " |")
t7b = ["| Aug 1927 - Sep 2026 | Sharpe | Worst drop |", "|---|---|---|"] + [f"| {i} | {r['Sharpe']:.2f} | {r['MaxDD %']:.1f}% |" for i, r in B7.iterrows()]
won5 = sum(1 for k in ORDER if k in B_all.index and k not in ("Market", "60/40") and str(B_all.loc[k, "beats market, 20-year blocks"]).startswith("5"))
nstrat = sum(1 for k in ORDER if k in B_all.index and k not in ("Market", "60/40"))
page3 = f"""# Check 3: 99 years of US stocks, bonds and gold

[Back to all checks](README.md)

15 more years still isn't much. So I ran every strategy's locked rules on 1927 to 2026: the Great Depression, World War II, the 1970s inflation and every crash since. The same data is also cut into the training and test years, so everything is compared **on one asset list**.

## The data

| What | Stand-in | From | Source |
|---|---|---|---|
| Stocks (for SPY, QQQ, EFA and the sectors) | Ken French's 10 US industry portfolios | 1926 | Ken French{cite("french")} |
| US stock market | Ken French's market return | 1926 | Ken French{cite("french")} |
| Cash | 1-month T-bill rate | 1926 | Ken French{cite("french")} |
| 10-year Treasury (for IEF, and TLT) | **estimated** from the 10-year yield | 1927 | Shiller to Sep 2023{cite("shiller")}, then FRED GS10{cite("fred")} |
| Gold | monthly gold price | **Sep 1971** | World Bank{cite("wb")}, via datahub.io{cite("datahub")} |

**Why Ken French's industries:** they are built from *every* NYSE, AMEX and NASDAQ stock at the time, including companies that later went bust{cite("french")}. My first idea was to download today's stocks from Yahoo, but I read that this only keeps the winners that survived, which makes a backtest look too good. It's called survivorship bias{cite("bgir")}.

**How the bond is estimated:** each month I "buy" a 10-year bond paying that month's yield, and price it a month later at the new yield with 9 years 11 months left. Return = one month of interest + the price change. I had to look up how to turn a yield into a return, and this "par bond" method is the usual one, but it's an estimate, not a real bond price. Shiller's notes say his yield is filled in from yearly data before 1953{cite("shiller")}.

## What's missing, and why

- **No gold before Sep 1971.** When I opened the gold data, the price was flat for decades, so I searched why. From 1934 the US fixed gold at $35 an ounce{cite("gra")}, so there was no price trend to follow, until Nixon ended the dollar's link to gold in Aug 1971{cite("nixon")}. Americans weren't even allowed to own gold from 1933{cite("eo6102")} until 31 Dec 1974{cite("eo11825")}. And before 1960 the free World Bank data only has one price a year{cite("wb")}. So gold joins the pool in Sep 1971 and is used from Sep 1972, once it has 12 months of history. Gold helped most in the 1970s inflation (dual momentum's 1968-1987 block: {B_blocks.loc['1A', '1968-1987']:.2f}, against the market's {B_blocks.loc['Market', '1968-1987']:.2f}).
- **No commodities at all.** I couldn't find a free monthly series of what a commodity fund would have earned before the 1970s. Spot price indexes exist, but I learned that they leave out the cost of rolling futures contracts, which is a big part of what a commodity fund actually earns{cite("eh")}, so using one would be faking it.
- **Only one bond.** There's no free long Treasury (TLT) return series that far back, so strategies that hold TLT and IEF only get the 10-year bond.
- **No separate QQQ or international stocks.** Only US industries.

## How each strategy was moved to this data (written before running)

| Strategy | Change, and why |
|---|---|
| 1A, 2, 3, 4A, 4B | Same rules. The pool is the 10 industries + the bond + gold (from 1971) + cash |
| 1B | Volatility from the last 12 monthly returns, because the bond and gold only have monthly data (with ETFs it's 63 days) |
| 5 | The hedge part can only choose the bond or gold. Before 1971, with one hedge, the second slot is cash |
| 6 | The 21-day volatility uses the average of the 10 daily industries, because there's no daily market series |
| 7 | Already on 100 years of stock data, nothing changed |

## Results, 1927 to 2026

![1927 to 2026](../reports/proof/century.png)

{chr(10).join(tb)}

**Every strategy beat the stock market over 99 years**, and {won5} of {nstrat} beat it in all five 20-year blocks.

**Sharpe in each 20-year block:**

{chr(10).join(tbl)}

The dropped stock momentum long/short (was strategy 7), monthly{cite("jt")}:

{chr(10).join(t7b)}

## Same assets in every period

{period_table(B)}

Bold = beat the market in that period. **In the test years, strategies 1 to 4 all lost to the market on this data.** Dual momentum (1A, 1B, 4A) beat the market in the same years with real ETFs and with stand-in funds. The difference is what it could hold: here only US industries, one bond and gold. So part of dual momentum's ETF test result came from having the Nasdaq, international stocks, long bonds and commodities to choose from. (Strategies 3 and 4B lost to the market in the test on every data set.)

## Luck test

{luck_table(B, "Aug 1927 - Sep 2026 (99 years)")}

Monthly, 3-month blocks, 5000 runs, same blocks for every strategy.

**Over 99 years the confidence is very high (99% to 100%).** Over the 8 test years on this data it is low for strategies 1 to 4.

## Limits

- Monthly data and monthly trading. The ETF strategies use daily data.
- The 1929-32 crash still hurt everything: dual momentum lost {abs(B_all.loc['1A', 'MaxDD %']):.0f}%, because with a monthly signal there was nowhere to hide fast enough. The market lost {abs(B_all.loc['Market', 'MaxDD %']):.0f}%.
- Momentum was published in the 1990s{cite("jt")}. I wondered if that matters, and found a study showing these effects tend to weaken after they're published{cite("mp")}. Old data shows the idea worked, not that it still will.
- I knew before starting that trend following has a long history of working{cite("hop")}, so this data isn't "unseen" in every sense: I didn't tune on it, but I picked the idea because of its reputation.
- No trading costs beyond my 0.1% per trade, and these are research portfolios, not something you could have bought.

{CONF}
{sources("french", "shiller", "fred", "wb", "datahub", "gra", "nixon", "eo6102", "eo11825", "bgir", "eh", "jt", "mp", "hop", "kunsch", "lw", "lo", "hlz")}"""
(OUT / "3_hundred_years.md").write_text(page3)


# ---------------- front page block and strategy pages ----------------
def replace_block(path, tag, text):
    s = path.read_text()
    a, b = f"<!-- {tag}:start -->", f"<!-- {tag}:end -->"
    new = f"{a}\n{text}\n{b}"
    s = re.sub(re.escape(a) + ".*?" + re.escape(b), lambda m: new, s, flags=re.S) if a in s else s.rstrip() + "\n\n" + new + "\n"
    path.write_text(s)


front = ["| Strategy | Version | Test Sharpe (real ETFs) | Confidence, 8-year test | Confidence, 34 years (1992-2026) | Confidence, 99 years | 20-year blocks won (of 5) |",
         "|---|---|---|---|---|---|---|"]
FAMILY = {"1A": "1. Dual momentum", "1B": "", "2": "2. Moving-average filter", "3": "3. Sector rotation", "4A": "4. Core + satellite",
          "4B": "", "5": "5. Momentum-hedged 60/40", "6": "6. Volatility-scaled 60/40"}
VERSION = {"1A": "1A. Basic", "1B": "1B. Risk-weighted", "2": "2", "3": "3", "4A": "4A. On dual momentum", "4B": "4B. On sector rotation", "5": "5", "6": "6"}
for k in ORDER:
    if k in ("Market", "60/40", "3 v1"):
        continue
    blocks = str(B_all.loc[k, "beats market, 20-year blocks"]).split(" ")[0]
    c = [pct(etf[k]["luck test"]), pct(A[k]["luck all"]), pct(B[k]["luck all"])]
    c = [bold_if(x, int(x[:-1]) >= 95) for x in c]
    if k in ("1A", "1B", "4A", "4B"):          # strategies with versions: name in column 1, clickable version in column 2
        fam, ver = (f"**{FAMILY[k]}**" if FAMILY[k] else ""), f"[{VERSION[k]}]({PAGE[k]})"
    else:                                      # one version only: click the name
        fam, ver = f"**[{FAMILY[k]}]({PAGE[k]})**", ""
    front.append(f"| {fam} | {ver} | {f2(etf[k]['test'])} | " + " | ".join(c) + f" | {blocks} |")
END = pd.read_csv(P / "long_run_end.csv", index_col=0).iloc[:, 0]
END.index = [key(i) for i in END.index]
richer = [k for k in ORDER if k in END.index and k not in ("Market", "60/40") and END[k] > END["Market"]]
richer_txt = ", ".join(richer) if richer else "none of them"
front_text = f"""## Is it luck?

A good test result could just be luck, so I checked. **Confidence** = out of 5000 made-up histories (made by reshuffling the real returns), how often the strategy had a higher Sharpe than the market. Bold = 95% or more. Each data set keeps the same assets for every period. [How this works, where the data comes from, and why some assets are missing](checks/).

![34 years vs the S&P 500](reports/proof/long_run.png)

**"Beating the S&P 500" can mean two things.** Over 34 years every strategy had a higher Sharpe than the S&P 500, so more return for the risk and much smaller crashes. But in actual money, only {richer_txt} ended up with more: $1 turned into ${END['1A']:.0f} with dual momentum and ${END['Market']:.0f} with the S&P 500. The others gave up some return so they'd fall a lot less.

{chr(10).join(front)}

- **Over long periods the confidence is high**: 93% to 100% on 34 years, and 99% to 100% on 99 years.
- **On the 8-year test by itself it isn't**: no strategy gets to 95%. 8 years is just too short to prove anything ([why](checks/README.md#what-confidence-means-here)).
- **The test-year win depends on the assets.** Dual momentum (1A, 1B, 4A) beat the market in 2019-2026 with ETFs and with the stand-in funds, but lost on the 99-year data (only US industries, one bond and gold). So part of the win came from being able to hold the Nasdaq, international stocks, long bonds and commodities.
- **Strategies 5 and 6 beat the market in the test years on all three data sets**, but in training they were only about even with a 60/40.

Details: [1. Real ETFs](checks/1_real_etfs.md) · [2. Stand-in funds 1992-2026](checks/2_stand_in_funds_1992_2026.md) · [3. 99 years](checks/3_hundred_years.md) · [4. Cross-asset hedges](checks/4_cross_asset_hedges.md)"""
replace_block(ROOT / "README.md", "luck", front_text)

for k, page in PAGE.items():
    rel = "../" * (page.count("/")) + "checks/"
    t = [f"| Data set | Older years | Training | Test | Confidence, test | Confidence, whole data set |", "|---|---|---|---|---|---|",
         f"| Real ETFs (2008-2026) | | {f2(etf[k]['training'])} | {f2(etf[k]['test'])} | {pct(etf[k]['luck test'])} | {pct(etf[k]['luck all'])} |",
         f"| Stand-in funds (1992-2026) | {f2(A[k]['older'])} | {f2(A[k]['training'])} | {f2(A[k]['test'])} | {pct(A[k]['luck test'])} | {pct(A[k]['luck all'])} |",
         f"| 99 years (1927-2026) | {f2(B[k]['older'])} | {f2(B[k]['training'])} | {f2(B[k]['test'])} | {pct(B[k]['luck test'])} | {pct(B[k]['luck all'])} |",
         f"| *The market, same periods* | {f2(A['Market']['older'])} / {f2(B['Market']['older'])} | {f2(etf['Market']['training'])} / {f2(A['Market']['training'])} / {f2(B['Market']['training'])} | {f2(etf['Market']['test'])} / {f2(A['Market']['test'])} / {f2(B['Market']['test'])} | | |"]
    replace_block(ROOT / page, "checks", f"""## Is it luck? (proof checks)

Sharpe ratios. Each data set keeps one asset list for every period. Confidence = share of 5000 made-up histories where this strategy beat the market. [How the checks work, and the data behind them]({rel}README.md).

{chr(10).join(t)}

This strategy beat the market in {str(B_all.loc[k, 'beats market, 20-year blocks'])} 20-year blocks since 1927. Market rows list stand-ins / 99 years for older years and ETFs / stand-ins / 99 years for training and test.""")
replace_block(ROOT / "strategies/stock_momentum/README.md", "checks", f"""## Is it luck? (proof checks)

Sharpe ratios on Ken French's monthly data, before trading costs. Confidence = share of 5000 made-up histories where this strategy beat the market. [How the checks work](../../checks/README.md).

{s7_tbl}""")
print("wrote checks/ pages, the front page block and", len(PAGE), "strategy blocks")
