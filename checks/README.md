# Is it luck? Every check, on the same assets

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

| Sharpe | Real ETFs: training | Real ETFs: test | Stand-in funds: 1992-2008 | Stand-ins: training | Stand-ins: test | 99 years: 1927-2008 | 99 years: training | 99 years: test |
|---|---|---|---|---|---|---|---|---|
| 1A. Dual momentum | 0.64 | 1.07 | 0.92 | 0.49 | 1.11 | 0.65 | 0.95 | 0.76 |
| 1B. Dual momentum, risk-weighted | 0.71 | 0.97 | 0.91 | 0.62 | 1.09 | 0.66 | 1.03 | 0.78 |
| 2. MA filter | 0.48 | 0.85 | 1.03 | 0.42 | 0.74 | 0.62 | 0.96 | 0.70 |
| 3. Sector rotation | 0.69 | 0.68 | 0.73 | 0.76 | 0.75 | 0.66 | 0.97 | 0.75 |
| 3 v1. Sectors only (first version) |  |  | 0.70 | 0.71 | 0.53 | 0.60 | 0.86 | 0.61 |
| 4A. Dual momentum + core | 0.75 | 0.99 | 0.83 | 0.63 | 1.03 | 0.60 | 0.92 | 0.81 |
| 4B. Sector rotation + core | 0.78 | 0.69 | 0.74 | 0.80 | 0.76 | 0.65 | 1.00 | 0.75 |
| 5. Momentum-hedged 60/40 | 0.51 | 0.98 | 0.65 | 0.48 | 0.99 | 0.47 | 0.68 | 1.04 |
| 6. Volatility-scaled 60/40 | 0.66 | 0.99 | 0.66 | 0.61 | 1.01 | 0.51 | 0.91 | 1.03 |
| The market | 0.47 | 0.79 | 0.43 | 0.46 | 0.77 | 0.40 | 0.57 | 0.85 |
| 60/40 | 0.65 | 0.71 | 0.52 | 0.58 | 0.73 | 0.44 | 0.71 | 0.73 |

The market is SPY for the ETFs, the Vanguard 500 fund for the stand-ins, and Ken French's US market for the 99 years.

**Confidence: in how many of 5000 made-up histories did the strategy beat the market?** Bold = 95% or more.

| % of 5000 histories beating the market | Real ETFs: test (8 yrs) | Real ETFs: 2008-2026 (18 yrs) | Stand-ins: test (8 yrs) | Stand-ins: 1992-2026 (34 yrs) | 99 years: test (8 yrs) | 99 years: 1927-2026 (99 yrs) |
|---|---|---|---|---|---|---|
| 1A. Dual momentum | 82% | 86% | 88% | **97%** | 39% | **100%** |
| 1B. Dual momentum, risk-weighted | 71% | 84% | 85% | **98%** | 44% | **100%** |
| 2. MA filter | 56% | 57% | 48% | 93% | 34% | **100%** |
| 3. Sector rotation | 30% | 68% | 52% | **98%** | 39% | **100%** |
| 3 v1. Sectors only (first version) |  |  | 18% | 85% | 19% | **99%** |
| 4A. Dual momentum + core | 87% | **98%** | **95%** | **100%** | 44% | **100%** |
| 4B. Sector rotation + core | 29% | 81% | 54% | **99%** | 35% | **100%** |
| 5. Momentum-hedged 60/40 | 90% | 89% | 94% | **99%** | **96%** | **100%** |
| 6. Volatility-scaled 60/40 | 83% | 92% | 91% | **99%** | 92% | **100%** |
| 60/40 | 19% | 91% | 24% | **99%** | 16% | **95%** |

## What this says, honestly

1. **Over long periods, the confidence is high.** On 34 years of stand-in funds most strategies beat the market in 93% to 100% of the made-up histories, and on 99 years almost all of them in 99% to 100%. That's the strongest evidence I have, and after getting these results I searched whether anyone had found the same. They had: published research finds trend following worked over more than a century [[hop]](https://doi.org/10.3905/jpm.2017.44.1.015) [[mop]](https://doi.org/10.1016/j.jfineco.2011.11.003).
2. **Over the 8-year test alone, the confidence is not high.** With real ETFs the best is 90% (strategy 5) and dual momentum is 82%. None reach 95%. That's expected: 8 years is too short (see below), so the test is a sanity check, not proof.
3. **The test-period win depends on the assets.** On the stand-in funds (same kinds of assets as the ETFs) dual momentum's test result looks like the ETFs: 1.11 vs 0.77. On the 99-year data (only US industries, one bond and gold) it lost to the market in the same years: 0.76 vs 0.85. So in 2019-2026 the win came partly from *what* it could hold (Nasdaq, international stocks, long bonds, commodities), not only from the rule.
4. **Strategies 5 and 6 are the most consistent in the test years**: they beat the market on all three data sets in 2019-2026. But in training they were close to or below 60/40.

## Dropped experiment: stock momentum long/short (was strategy 7)

I dropped this one, but here are its checks too. It can't use ETFs (it needs thousands of stocks), so it has one data set: Ken French's monthly momentum portfolios, built from every US stock at the time, dead ones included [[french]](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html). Same periods, same luck test (3-month blocks, 5000 runs), before trading costs.

| | 1927-2008 | Training | Test | Confidence, test (8 yrs) | Confidence, 1992-2026 (34 yrs) | Confidence, 1927-2026 (99 yrs) | 20-year blocks won |
|---|---|---|---|---|---|---|---|
| 7A. Long/short | 0.59 | 0.07 | 0.18 | 13% | 15% | 60% | 3 of 5 |
| 7B. Long/short + volatility scaling | 0.89 | 0.29 | 0.29 | 19% | 33% | 98% | 4 of 5 |
| US stock market | 0.39 | 0.57 | 0.85 |  |  |  |  |

Over 99 years the volatility-scaled version is very likely real (98%), which matches published research on momentum [[jt]](https://doi.org/10.1111/j.1540-6261.1993.tb04702.x) [[bsc]](https://doi.org/10.1016/j.jfineco.2014.11.010). But since 1992 the evidence is weak, and in the test years it lost clearly to the market. I read this as: the effect existed, but it's been much weaker recently, and anomalies tend to fade once they're published [[mp]](https://doi.org/10.1111/jofi.12365).

### What "confidence" means here

A Sharpe ratio from a few years of data is only an estimate. To see how much it could move by chance, I make up 5000 other histories by cutting the real returns into short blocks and putting them back together in a random order (I first tried shuffling single days, but that breaks up crashes into random bad days. Reading around, I found this is a known problem and the fix is a *block bootstrap*, which keeps streaks together [[kunsch]](https://doi.org/10.1214/aos/1176347265)). Every strategy and the market get **the same made-up histories**, so they're always compared on the same luck. I got this idea from a paper on how to compare two Sharpe ratios properly [[lw]](https://econpapers.repec.org/RePEc:eee:empfin:v:15:y:2008:i:5:p:850-859).

The number I report is **the share of those 5000 histories where the strategy had a higher Sharpe than the market**. Roughly: 97% means "only about 3 in 100 made-up histories show it losing to the market". I wasn't sure what number counts as "good enough", so I looked it up: researchers usually want 95% or more before calling something real, and more when many ideas were tried, because some will look good just by chance [[hlz]](https://doi.org/10.1093/rfs/hhv059). I tried 9 strategies, so I read anything under 95% as "not proven".

Why 8 years can't give a high number: I wanted to know how long a test needs to be, and found that the uncertainty of a Sharpe ratio only shrinks with the square root of the number of years [[lo]](https://doi.org/10.2469/faj.v58.n4.2453). With a Sharpe near 1, 8 years leaves a standard error of about 0.4, so two strategies 0.3 apart can't be told apart. 34 or 99 years can.

## The checks

1. [Real ETFs, 2008-2026](1_real_etfs.md): training, test and the luck test on the real data.
2. [Stand-in funds, 1992-2026](2_stand_in_funds_1992_2026.md): 15 years before my data plus the same training and test years, gold included from 2000.
3. [99 years of US stocks, bonds and gold, 1927-2026](3_hundred_years.md): why some assets are missing and what replaced them.
4. [Cross-asset hedges](4_cross_asset_hedges.md): when bonds protect stocks and when they don't (analysis behind strategies 5 and 6).

## Sources

- **[french]** [Ken French Data Library (industry portfolios, market, T-bill, momentum deciles)](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html)
- **[jt]** [Jegadeesh and Titman (1993), Returns to Buying Winners and Selling Losers](https://doi.org/10.1111/j.1540-6261.1993.tb04702.x)
- **[bsc]** [Barroso and Santa-Clara (2015), Momentum Has Its Moments (volatility scaling)](https://doi.org/10.1016/j.jfineco.2014.11.010)
- **[mp]** [McLean and Pontiff (2016), Does Academic Research Destroy Stock Return Predictability?](https://doi.org/10.1111/jofi.12365)
- **[kunsch]** [Künsch (1989), The jackknife and the bootstrap for general stationary observations (block bootstrap)](https://doi.org/10.1214/aos/1176347265)
- **[lw]** [Ledoit and Wolf (2008), Robust performance hypothesis testing with the Sharpe ratio, J. of Empirical Finance](https://econpapers.repec.org/RePEc:eee:empfin:v:15:y:2008:i:5:p:850-859)
- **[lo]** [Lo (2002), The Statistics of Sharpe Ratios, Financial Analysts Journal](https://doi.org/10.2469/faj.v58.n4.2453)
- **[hlz]** [Harvey, Liu and Zhu (2016), ... and the Cross-Section of Expected Returns (testing many ideas)](https://doi.org/10.1093/rfs/hhv059)
- **[hop]** [Hurst, Ooi and Pedersen (2017), A Century of Evidence on Trend-Following Investing](https://doi.org/10.3905/jpm.2017.44.1.015)
- **[mop]** [Moskowitz, Ooi and Pedersen (2012), Time Series Momentum](https://doi.org/10.1016/j.jfineco.2011.11.003)
