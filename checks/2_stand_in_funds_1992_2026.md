# Check 2: stand-in funds, 1992 to 2026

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
| GLD | gold futures (GC=F) [[gcf]](https://finance.yahoo.com/quote/GC=F/) | **Aug 2000** | the only free daily gold series on Yahoo |
| DBC | S&P GSCI commodity index (^SPGSCI) | 1985 | a broad commodity index, like DBC |
| BIL | 13-week T-bill yield (^IRX), turned into a daily return | 1985 | cash |
| 9 sector ETFs | Ken French's 10 daily industry portfolios [[french]](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html) | 1926 | sector ETFs started in Dec 1998 |

**Why the start is Nov 1992:** the intermediate Treasury fund starts in Oct 1991, and the strategies need 12 months of history first.

**Gold from 2000 only.** Before Aug 2000 there's no free *daily* gold series I could find, and the ETF strategies trade on daily data, so a monthly series would change how they work. The rule (same as check 3): an asset joins the pool once it has 12 months of history. Before that it is simply not there: dual momentum picks from the others, the moving-average filter keeps its gold seat in cash, and the hedged 60/40 picks from the other hedges.

## 1992 to 2008: years none of my strategies was built on

![1992 to 2008](../reports/proof/older_data.png)

| Nov 1992 - May 2008 | Sharpe | Worst drop |
|---|---|---|
| 1A. Dual momentum | **0.92** | -13.6% |
| 1B. Dual momentum, risk-weighted | **0.91** | -11.8% |
| 2. MA filter | **1.03** | -7.8% |
| 3. Sector rotation | **0.73** | -14.4% |
| 3 v1. Sectors only (first version) | **0.70** | -19.5% |
| 4A. Dual momentum + core | **0.83** | -14.9% |
| 4B. Sector rotation + core | **0.74** | -12.3% |
| 5. 60/40 with a momentum hedge | **0.65** | -29.1% |
| 6. 60/40 hedge + volatility scaling | **0.66** | -25.6% |
| The market | 0.43 | -47.5% |
| 60/40 | 0.52 | -24.0% |

Bold = beat the S&P 500. **Every strategy beat it, with a smaller worst drop.** This period had a long boom (the 1990s) and a slow three-year crash (2000-02), very different from 2008-2026.

Strategy 7 (stock momentum long/short) uses Ken French's monthly stock data, so it sits in its own table:

| Nov 1992 - May 2008, monthly | Sharpe | Worst drop |
|---|---|---|
| 7A. Long/short | 0.59 | -50.5% |
| 7B. Long/short + volatility scaling | 0.73 | -21.1% |
| US stock market | 0.50 | -45.0% |

## Same assets in every period

| Sharpe | 1992/1927 to 2008 | Training 2008-2018 | Test 2019-2026 |
|---|---|---|---|
| 1A. Dual momentum | **0.92** | **0.49** | **1.11** |
| 1B. Dual momentum, risk-weighted | **0.91** | **0.62** | **1.09** |
| 2. MA filter | **1.03** | 0.42 | 0.74 |
| 3. Sector rotation | **0.73** | **0.76** | 0.75 |
| 3 v1. Sectors only (first version) | **0.70** | **0.71** | 0.53 |
| 4A. Dual momentum + core | **0.83** | **0.63** | **1.03** |
| 4B. Sector rotation + core | **0.74** | **0.80** | 0.76 |
| 5. 60/40 with a momentum hedge | **0.65** | **0.48** | **0.99** |
| 6. 60/40 hedge + volatility scaling | **0.66** | **0.61** | **1.01** |
| The market | 0.43 | 0.46 | 0.77 |
| 60/40 | 0.52 | 0.58 | 0.73 |

Bold = beat the S&P 500 (VFINX) in that period. The training and test numbers look a lot like the real ETFs (dual momentum test: 1.11 here, 1.07 with real ETFs), which says the stand-ins are a fair copy.

## Luck test

| | Test 2019-2026: Sharpe (95% range) | beat the market in | Nov 1992 - Sep 2026 (34 years): Sharpe (95% range) | beat the market in |
|---|---|---|---|---|
| 1A. Dual momentum | 1.11 (0.53 to 1.75) | 88% | 0.84 (0.52 to 1.14) | 97% |
| 1B. Dual momentum, risk-weighted | 1.09 (0.50 to 1.74) | 85% | 0.86 (0.55 to 1.17) | 98% |
| 2. MA filter | 0.74 (0.16 to 1.36) | 48% | 0.76 (0.46 to 1.07) | 93% |
| 3. Sector rotation | 0.75 (0.10 to 1.50) | 52% | 0.75 (0.45 to 1.06) | 98% |
| 3 v1. Sectors only (first version) | 0.53 (-0.12 to 1.31) | 18% | 0.65 (0.34 to 0.98) | 85% |
| 4A. Dual momentum + core | 1.03 (0.35 to 1.73) | 95% | 0.82 (0.51 to 1.13) | 100% |
| 4B. Sector rotation + core | 0.76 (0.09 to 1.51) | 54% | 0.76 (0.46 to 1.08) | 99% |
| 5. 60/40 with a momentum hedge | 0.99 (0.30 to 1.72) | 94% | 0.67 (0.38 to 0.99) | 99% |
| 6. 60/40 hedge + volatility scaling | 1.01 (0.35 to 1.72) | 91% | 0.73 (0.44 to 1.04) | 99% |
| The market | 0.77 (0.08 to 1.51) |  | 0.52 (0.23 to 0.83) |  |
| 60/40 | 0.73 (0.04 to 1.46) | 24% | 0.59 (0.29 to 0.92) | 99% |

Daily, 21-day blocks, 5000 runs, same blocks for every strategy.

**On 34 years, every final strategy beats the S&P 500 in 93% to 100% of made-up histories.** On the 8-year test alone, only 4A (95%) gets there.

## Limits

- The stand-ins aren't the real ETFs. The Nasdaq-100 and commodity series are price only, so they leave out dividends and, for commodities, the cost of rolling futures (I didn't know about this at first, it turns out to matter a lot [[eh]](https://doi.org/10.2469/faj.v62.n2.4083)), and couldn't have been bought directly.
- Gold futures prices are a continuous series, close to the gold price but not exactly what GLD earned.
- Strategy 3 uses 10 industries instead of 9 sector ETFs.
- My first run on this data left gold out completely (Sharpe 0.90 for dual momentum). Adding gold from 2000, as the rule above says, gave 0.92.

### What "confidence" means here

A Sharpe ratio from a few years of data is only an estimate. To see how much it could move by chance, I make up 5000 other histories by cutting the real returns into short blocks and putting them back together in a random order (I first tried shuffling single days, but that breaks up crashes into random bad days. Reading around, I found this is a known problem and the fix is a *block bootstrap*, which keeps streaks together [[kunsch]](https://doi.org/10.1214/aos/1176347265)). Every strategy and the market get **the same made-up histories**, so they're always compared on the same luck. I got this idea from a paper on how to compare two Sharpe ratios properly [[lw]](https://econpapers.repec.org/RePEc:eee:empfin:v:15:y:2008:i:5:p:850-859).

The number I report is **the share of those 5000 histories where the strategy had a higher Sharpe than the market**. Roughly: 97% means "only about 3 in 100 made-up histories show it losing to the market". I wasn't sure what number counts as "good enough", so I looked it up: researchers usually want 95% or more before calling something real, and more when many ideas were tried, because some will look good just by chance [[hlz]](https://doi.org/10.1093/rfs/hhv059). I tried 9 strategies, so I read anything under 95% as "not proven".

Why 8 years can't give a high number: I wanted to know how long a test needs to be, and found that the uncertainty of a Sharpe ratio only shrinks with the square root of the number of years [[lo]](https://doi.org/10.2469/faj.v58.n4.2453). With a Sharpe near 1, 8 years leaves a standard error of about 0.4, so two strategies 0.3 apart can't be told apart. 34 or 99 years can.

## Sources

- **[french]** [Ken French Data Library (industry portfolios, market, T-bill, momentum deciles)](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html)
- **[gcf]** [Yahoo Finance, gold futures (GC=F)](https://finance.yahoo.com/quote/GC=F/)
- **[eh]** [Erb and Harvey (2006), The Strategic and Tactical Value of Commodity Futures (roll returns)](https://doi.org/10.2469/faj.v62.n2.4083)
- **[kunsch]** [Künsch (1989), The jackknife and the bootstrap for general stationary observations (block bootstrap)](https://doi.org/10.1214/aos/1176347265)
- **[lw]** [Ledoit and Wolf (2008), Robust performance hypothesis testing with the Sharpe ratio, J. of Empirical Finance](https://econpapers.repec.org/RePEc:eee:empfin:v:15:y:2008:i:5:p:850-859)
- **[lo]** [Lo (2002), The Statistics of Sharpe Ratios, Financial Analysts Journal](https://doi.org/10.2469/faj.v58.n4.2453)
- **[hlz]** [Harvey, Liu and Zhu (2016), ... and the Cross-Section of Expected Returns (testing many ideas)](https://doi.org/10.1093/rfs/hhv059)
