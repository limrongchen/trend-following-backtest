# Check 1: real ETFs, 2008 to 2026

[Back to all checks](README.md)

This is the main data: the real ETFs, daily, from Yahoo Finance. Settings were chosen on training (Jun 2008 to Dec 2018), written into `config.py`, then run once on the test (Jan 2019 to Sep 2026).

**Why the data stops in Sep 2026:** Ken French's data (used by strategy 7 and check 3) ends there [[french]](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html), and I wanted every data set to cover exactly the same test years. With data to early December 2026, dual momentum's test Sharpe was 0.96 and SPY's 0.74, because an October to December selloff was cut off. I'm keeping the aligned version, but the honest number with more data is lower.

## Training and test

| Sharpe | Training 2008-2018 | Test 2019-2026 |
|---|---|---|
| 1A. Dual momentum | **0.64** | **1.07** |
| 1B. Dual momentum, risk-weighted | **0.71** | **0.97** |
| 2. MA filter | **0.48** | **0.85** |
| 3. Sector rotation | **0.69** | 0.68 |
| 4A. Dual momentum + core | **0.75** | **0.99** |
| 4B. Sector rotation + core | **0.78** | 0.69 |
| 5. 60/40 with a momentum hedge | **0.51** | **0.98** |
| 6. 60/40 hedge + volatility scaling | **0.66** | **0.99** |
| The market | 0.47 | 0.79 |
| 60/40 | 0.65 | 0.71 |

Bold = beat SPY in that period.

## Luck test

![Bootstrap ranges](../reports/comparison/bootstrap.png)

| | Test 2019-2026: Sharpe (95% range) | beat SPY in | 2008-2026: beat SPY in |
|---|---|---|---|
| 1A. Dual momentum | 1.07 (0.50 to 1.66) | 82% | 86% |
| 1B. Dual momentum, risk-weighted | 0.97 (0.41 to 1.56) | 71% | 84% |
| 2. MA filter | 0.85 (0.27 to 1.45) | 56% | 57% |
| 3. Sector rotation | 0.68 (0.05 to 1.30) | 30% | 68% |
| 4A. Dual momentum + core | 0.99 (0.33 to 1.66) | 87% | 98% |
| 4B. Sector rotation + core | 0.69 (0.04 to 1.35) | 29% | 81% |
| 5. 60/40 with a momentum hedge | 0.98 (0.30 to 1.68) | 90% | 89% |
| 6. 60/40 hedge + volatility scaling | 0.99 (0.34 to 1.65) | 83% | 92% |
| The market | 0.79 (0.11 to 1.53) |  |  |
| 60/40 | 0.71 (0.01 to 1.45) | 19% | 91% |

Daily returns, 21-day blocks, 5000 runs ([`reports/bootstrap.py`](../reports/bootstrap.py), [full table](../reports/comparison/bootstrap.md)). The gap between dual momentum and SPY in the test had a 95% range of **-0.31 to 0.80**: it includes zero.

## What this tells me

- **No strategy reaches 95% on the 8-year test.** The closest are 5 (90%), 4A (87%) and 6 (83%). So on this data alone I can't say any of them beat SPY.
- **18 years (training + test) helps a bit:** 4A beats SPY in 98% of runs, 6 in 92%, 1A in 86%.
- That's why checks 2 and 3 exist: more years is the only way to get a sharper answer.

### What "confidence" means here

A Sharpe ratio from a few years of data is only an estimate. To see how much it could move by chance, I make up 5000 other histories by cutting the real returns into short blocks and putting them back together in a random order (I first tried shuffling single days, but that breaks up crashes into random bad days. Reading around, I found this is a known problem and the fix is a *block bootstrap*, which keeps streaks together [[kunsch]](https://doi.org/10.1214/aos/1176347265)). Every strategy and the market get **the same made-up histories**, so they're always compared on the same luck. I got this idea from a paper on how to compare two Sharpe ratios properly [[lw]](https://econpapers.repec.org/RePEc:eee:empfin:v:15:y:2008:i:5:p:850-859).

The number I report is **the share of those 5000 histories where the strategy had a higher Sharpe than the market**. Roughly: 97% means "only about 3 in 100 made-up histories show it losing to the market". I wasn't sure what number counts as "good enough", so I looked it up: researchers usually want 95% or more before calling something real, and more when many ideas were tried, because some will look good just by chance [[hlz]](https://doi.org/10.1093/rfs/hhv059). I tried 9 strategies, so I read anything under 95% as "not proven".

Why 8 years can't give a high number: I wanted to know how long a test needs to be, and found that the uncertainty of a Sharpe ratio only shrinks with the square root of the number of years [[lo]](https://doi.org/10.2469/faj.v58.n4.2453). With a Sharpe near 1, 8 years leaves a standard error of about 0.4, so two strategies 0.3 apart can't be told apart. 34 or 99 years can.

## Sources

- **[french]** [Ken French Data Library (industry portfolios, market, T-bill, momentum deciles)](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html)
- **[kunsch]** [Künsch (1989), The jackknife and the bootstrap for general stationary observations (block bootstrap)](https://doi.org/10.1214/aos/1176347265)
- **[lw]** [Ledoit and Wolf (2008), Robust performance hypothesis testing with the Sharpe ratio, J. of Empirical Finance](https://econpapers.repec.org/RePEc:eee:empfin:v:15:y:2008:i:5:p:850-859)
- **[lo]** [Lo (2002), The Statistics of Sharpe Ratios, Financial Analysts Journal](https://doi.org/10.2469/faj.v58.n4.2453)
- **[hlz]** [Harvey, Liu and Zhu (2016), ... and the Cross-Section of Expected Returns (testing many ideas)](https://doi.org/10.1093/rfs/hhv059)
