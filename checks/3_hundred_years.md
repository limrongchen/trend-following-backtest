# Check 3: 99 years of US stocks, bonds and gold

[Back to all checks](README.md)

15 more years still isn't much. So I ran every strategy's locked rules on 1927 to 2026: the Great Depression, World War II, the 1970s inflation and every crash since. The same data is also cut into the training and test years, so everything is compared **on one asset list**.

## The data

| What | Stand-in | From | Source |
|---|---|---|---|
| Stocks (for SPY, QQQ, EFA and the sectors) | Ken French's 10 US industry portfolios | 1926 | Ken French [[french]](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html) |
| US stock market | Ken French's market return | 1926 | Ken French [[french]](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html) |
| Cash | 1-month T-bill rate | 1926 | Ken French [[french]](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html) |
| 10-year Treasury (for IEF, and TLT) | **estimated** from the 10-year yield | 1927 | Shiller to Sep 2023 [[shiller]](http://www.econ.yale.edu/~shiller/data.htm), then FRED GS10 [[fred]](https://fred.stlouisfed.org/series/GS10) |
| Gold | monthly gold price | **Sep 1971** | World Bank [[wb]](https://www.worldbank.org/en/research/commodity-markets), via datahub.io [[datahub]](https://datahub.io/core/gold-prices) |

**Why Ken French's industries:** they are built from *every* NYSE, AMEX and NASDAQ stock at the time, including companies that later went bust [[french]](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html). My first idea was to download today's stocks from Yahoo, but I read that this only keeps the winners that survived, which makes a backtest look too good. It's called survivorship bias [[bgir]](https://doi.org/10.1093/rfs/5.4.553).

**How the bond is estimated:** each month I "buy" a 10-year bond paying that month's yield, and price it a month later at the new yield with 9 years 11 months left. Return = one month of interest + the price change. I had to look up how to turn a yield into a return, and this "par bond" method is the usual one, but it's an estimate, not a real bond price. Shiller's notes say his yield is filled in from yearly data before 1953 [[shiller]](http://www.econ.yale.edu/~shiller/data.htm).

## What's missing, and why

- **No gold before Sep 1971.** When I opened the gold data, the price was flat for decades, so I searched why. From 1934 the US fixed gold at $35 an ounce [[gra]](https://en.wikipedia.org/wiki/Gold_Reserve_Act), so there was no price trend to follow, until Nixon ended the dollar's link to gold in Aug 1971 [[nixon]](https://www.federalreservehistory.org/essays/gold-convertibility-ends). Americans weren't even allowed to own gold from 1933 [[eo6102]](https://www.presidency.ucsb.edu/documents/executive-order-6102-forbidding-the-hoarding-gold-coin-gold-bullion-and-gold-certificates) until 31 Dec 1974 [[eo11825]](https://www.archives.gov/federal-register/codification/executive-order/11825.html). And before 1960 the free World Bank data only has one price a year [[wb]](https://www.worldbank.org/en/research/commodity-markets). So gold joins the pool in Sep 1971 and is used from Sep 1972, once it has 12 months of history. Gold helped most in the 1970s inflation (dual momentum's 1968-1987 block: 0.46, against the market's 0.18).
- **No commodities at all.** I couldn't find a free monthly series of what a commodity fund would have earned before the 1970s. Spot price indexes exist, but I learned that they leave out the cost of rolling futures contracts, which is a big part of what a commodity fund actually earns [[eh]](https://doi.org/10.2469/faj.v62.n2.4083), so using one would be faking it.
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

| Aug 1927 - Sep 2026 | Sharpe | Worst drop | Beat the market in the five 20-year blocks |
|---|---|---|---|
| 1A. Dual momentum | 0.69 | -63.1% | 5 of 5 |
| 1B. Dual momentum, risk-weighted | 0.70 | -53.8% | 5 of 5 |
| 2. MA filter | 0.66 | -43.9% | 5 of 5 |
| 3. Sector rotation | 0.69 | -43.7% | 5 of 5 |
| 3 v1. Sectors only (first version) | 0.62 | -64.8% | 5 of 5 |
| 4A. Dual momentum + core | 0.64 | -58.0% | 5 of 5 |
| 4B. Sector rotation + core | 0.69 | -41.4% | 5 of 5 |
| 5. 60/40 with a momentum hedge | 0.53 | -63.3% | 4 of 5 |
| 6. 60/40 hedge + volatility scaling | 0.58 | -45.3% | 4 of 5 |
| The market | 0.44 | -83.7% |  |
| 60/40 | 0.48 | -62.9% | 3 of 5 |

**Every strategy beat the stock market over 99 years**, and 7 of 9 beat it in all five 20-year blocks.

**Sharpe in each 20-year block:**

| Sharpe | 1928-1947 | 1948-1967 | 1968-1987 | 1988-2007 | 2008-2026 |
|---|---|---|---|---|---|
| 1A. Dual momentum | 0.43 | 1.18 | 0.46 | 0.78 | 0.84 |
| 1B. Dual momentum, risk-weighted | 0.51 | 1.13 | 0.43 | 0.78 | 0.89 |
| 2. MA filter | 0.47 | 1.19 | 0.34 | 0.76 | 0.82 |
| 3. Sector rotation | 0.49 | 1.24 | 0.42 | 0.75 | 0.85 |
| 3 v1. Sectors only (first version) | 0.40 | 1.17 | 0.34 | 0.76 | 0.69 |
| 4A. Dual momentum + core | 0.42 | 1.13 | 0.35 | 0.80 | 0.85 |
| 4B. Sector rotation + core | 0.49 | 1.21 | 0.38 | 0.79 | 0.87 |
| 5. 60/40 with a momentum hedge | 0.29 | 0.97 | 0.39 | 0.65 | 0.83 |
| 6. 60/40 hedge + volatility scaling | 0.29 | 0.98 | 0.39 | 0.61 | 0.95 |
| The market | 0.26 | 0.98 | 0.18 | 0.57 | 0.67 |
| 60/40 | 0.32 | 0.95 | 0.18 | 0.70 | 0.70 |

Strategy 7 (stock momentum long/short), monthly [[jt]](https://doi.org/10.1111/j.1540-6261.1993.tb04702.x):

| Aug 1927 - Sep 2026 | Sharpe | Worst drop |
|---|---|---|
| 7A. Long/short | 0.49 | -95.5% |
| 7B. Long/short + volatility scaling | 0.77 | -32.0% |
| US stock market | 0.44 | -83.7% |

## Same assets in every period

| Sharpe | 1992/1927 to 2008 | Training 2008-2018 | Test 2019-2026 |
|---|---|---|---|
| 1A. Dual momentum | **0.65** | **0.95** | 0.76 |
| 1B. Dual momentum, risk-weighted | **0.66** | **1.03** | 0.78 |
| 2. MA filter | **0.62** | **0.96** | 0.70 |
| 3. Sector rotation | **0.66** | **0.97** | 0.75 |
| 3 v1. Sectors only (first version) | **0.60** | **0.86** | 0.61 |
| 4A. Dual momentum + core | **0.60** | **0.92** | 0.81 |
| 4B. Sector rotation + core | **0.65** | **1.00** | 0.75 |
| 5. 60/40 with a momentum hedge | **0.47** | **0.68** | **1.04** |
| 6. 60/40 hedge + volatility scaling | **0.51** | **0.91** | **1.03** |
| The market | 0.40 | 0.57 | 0.85 |
| 60/40 | 0.44 | 0.71 | 0.73 |

Bold = beat the market in that period. **In the test years, strategies 1 to 4 all lost to the market on this data.** Dual momentum (1A, 1B, 4A) beat the market in the same years with real ETFs and with stand-in funds. The difference is what it could hold: here only US industries, one bond and gold. So part of dual momentum's ETF test result came from having the Nasdaq, international stocks, long bonds and commodities to choose from. (Strategies 3 and 4B lost to the market in the test on every data set.)

## Luck test

| | Test 2019-2026: Sharpe (95% range) | beat the market in | Aug 1927 - Sep 2026 (99 years): Sharpe (95% range) | beat the market in |
|---|---|---|---|---|
| 1A. Dual momentum | 0.76 (0.14 to 1.37) | 39% | 0.69 (0.47 to 0.91) | 100% |
| 1B. Dual momentum, risk-weighted | 0.78 (0.19 to 1.42) | 44% | 0.70 (0.49 to 0.92) | 100% |
| 2. MA filter | 0.70 (0.08 to 1.40) | 34% | 0.66 (0.44 to 0.88) | 100% |
| 3. Sector rotation | 0.75 (0.12 to 1.45) | 39% | 0.69 (0.48 to 0.91) | 100% |
| 3 v1. Sectors only (first version) | 0.61 (-0.06 to 1.29) | 19% | 0.62 (0.41 to 0.84) | 99% |
| 4A. Dual momentum + core | 0.81 (0.17 to 1.48) | 44% | 0.64 (0.43 to 0.86) | 100% |
| 4B. Sector rotation + core | 0.75 (0.13 to 1.45) | 35% | 0.69 (0.48 to 0.91) | 100% |
| 5. 60/40 with a momentum hedge | 1.04 (0.40 to 1.75) | 96% | 0.53 (0.33 to 0.74) | 100% |
| 6. 60/40 hedge + volatility scaling | 1.03 (0.39 to 1.75) | 92% | 0.58 (0.37 to 0.80) | 100% |
| The market | 0.85 (0.17 to 1.55) |  | 0.44 (0.24 to 0.65) |  |
| 60/40 | 0.73 (0.07 to 1.43) | 16% | 0.48 (0.27 to 0.69) | 95% |

Monthly, 3-month blocks, 5000 runs, same blocks for every strategy.

**Over 99 years the confidence is very high (99% to 100%).** Over the 8 test years on this data it is low for strategies 1 to 4.

## Limits

- Monthly data and monthly trading. The ETF strategies use daily data.
- The 1929-32 crash still hurt everything: dual momentum lost 63%, because with a monthly signal there was nowhere to hide fast enough. The market lost 84%.
- Momentum was published in the 1990s [[jt]](https://doi.org/10.1111/j.1540-6261.1993.tb04702.x). I wondered if that matters, and found a study showing these effects tend to weaken after they're published [[mp]](https://doi.org/10.1111/jofi.12365). Old data shows the idea worked, not that it still will.
- I knew before starting that trend following has a long history of working [[hop]](https://doi.org/10.3905/jpm.2017.44.1.015), so this data isn't "unseen" in every sense: I didn't tune on it, but I picked the idea because of its reputation.
- No trading costs beyond my 0.1% per trade, and these are research portfolios, not something you could have bought.

### What "confidence" means here

A Sharpe ratio from a few years of data is only an estimate. To see how much it could move by chance, I make up 5000 other histories by cutting the real returns into short blocks and putting them back together in a random order (I first tried shuffling single days, but that breaks up crashes into random bad days. Reading around, I found this is a known problem and the fix is a *block bootstrap*, which keeps streaks together [[kunsch]](https://doi.org/10.1214/aos/1176347265)). Every strategy and the market get **the same made-up histories**, so they're always compared on the same luck. I got this idea from a paper on how to compare two Sharpe ratios properly [[lw]](https://econpapers.repec.org/RePEc:eee:empfin:v:15:y:2008:i:5:p:850-859).

The number I report is **the share of those 5000 histories where the strategy had a higher Sharpe than the market**. Roughly: 97% means "only about 3 in 100 made-up histories show it losing to the market". I wasn't sure what number counts as "good enough", so I looked it up: researchers usually want 95% or more before calling something real, and more when many ideas were tried, because some will look good just by chance [[hlz]](https://doi.org/10.1093/rfs/hhv059). I tried 9 strategies, so I read anything under 95% as "not proven".

Why 8 years can't give a high number: I wanted to know how long a test needs to be, and found that the uncertainty of a Sharpe ratio only shrinks with the square root of the number of years [[lo]](https://doi.org/10.2469/faj.v58.n4.2453). With a Sharpe near 1, 8 years leaves a standard error of about 0.4, so two strategies 0.3 apart can't be told apart. 34 or 99 years can.

## Sources

- **[french]** [Ken French Data Library (industry portfolios, market, T-bill, momentum deciles)](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html)
- **[shiller]** [Robert Shiller, Online Data (ie_data.xls, 10-year Treasury yield since 1871)](http://www.econ.yale.edu/~shiller/data.htm)
- **[fred]** [FRED, 10-Year Treasury Constant Maturity Rate (GS10)](https://fred.stlouisfed.org/series/GS10)
- **[wb]** [World Bank Commodity Price Data (Pink Sheet)](https://www.worldbank.org/en/research/commodity-markets)
- **[datahub]** [datahub.io, gold prices (monthly, from the World Bank)](https://datahub.io/core/gold-prices)
- **[gra]** [Gold Reserve Act of 1934 (gold set at $35 an ounce)](https://en.wikipedia.org/wiki/Gold_Reserve_Act)
- **[nixon]** [Federal Reserve History: Nixon ends convertibility of US dollars to gold (Aug 1971)](https://www.federalreservehistory.org/essays/gold-convertibility-ends)
- **[eo6102]** [Executive Order 6102 (1933), American Presidency Project](https://www.presidency.ucsb.edu/documents/executive-order-6102-forbidding-the-hoarding-gold-coin-gold-bullion-and-gold-certificates)
- **[eo11825]** [Executive Order 11825 (1974), effective 31 Dec 1974, National Archives](https://www.archives.gov/federal-register/codification/executive-order/11825.html)
- **[bgir]** [Brown, Goetzmann, Ibbotson and Ross (1992), Survivorship Bias in Performance Studies](https://doi.org/10.1093/rfs/5.4.553)
- **[eh]** [Erb and Harvey (2006), The Strategic and Tactical Value of Commodity Futures (roll returns)](https://doi.org/10.2469/faj.v62.n2.4083)
- **[jt]** [Jegadeesh and Titman (1993), Returns to Buying Winners and Selling Losers](https://doi.org/10.1111/j.1540-6261.1993.tb04702.x)
- **[mp]** [McLean and Pontiff (2016), Does Academic Research Destroy Stock Return Predictability?](https://doi.org/10.1111/jofi.12365)
- **[hop]** [Hurst, Ooi and Pedersen (2017), A Century of Evidence on Trend-Following Investing](https://doi.org/10.3905/jpm.2017.44.1.015)
- **[kunsch]** [Künsch (1989), The jackknife and the bootstrap for general stationary observations (block bootstrap)](https://doi.org/10.1214/aos/1176347265)
- **[lw]** [Ledoit and Wolf (2008), Robust performance hypothesis testing with the Sharpe ratio, J. of Empirical Finance](https://econpapers.repec.org/RePEc:eee:empfin:v:15:y:2008:i:5:p:850-859)
- **[lo]** [Lo (2002), The Statistics of Sharpe Ratios, Financial Analysts Journal](https://doi.org/10.2469/faj.v58.n4.2453)
- **[hlz]** [Harvey, Liu and Zhu (2016), ... and the Cross-Section of Expected Returns (testing many ideas)](https://doi.org/10.1093/rfs/hhv059)
