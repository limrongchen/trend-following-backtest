# Strategy 7: Stock Momentum Long/Short (1928-2026)

Every month, buy the 10% of US stocks that went up the most over the past year and short the 10% that went down the most. It's market neutral: it doesn't need the market to go up. Two versions: **7A** is the plain long/short, **7B** adds volatility scaling, which cuts the position when it gets jumpy.

**Headline result:** on the same periods as my other strategies (pick settings on 2008-2018, test on 2019-2026), 7B had a test Sharpe of only **0.29**, far below the US stock market's 0.85. Over 100 years it looks much better (test 1976-2026: 0.71 vs 0.56), but almost all of that comes from before 2008. All before trading costs.

## Same periods as my other strategies

To compare it fairly with strategies 1 to 5, I used the same split: settings chosen on Jun 2008 to Dec 2018, test on Jan 2019 onwards, run once. Same grid and same rule as below.

| Training 2008-2018, Sharpe | 6 months | 12 months |
|---|---|---|
| Target 10% | 0.25 | 0.29 |
| Target 12% | 0.24 | **0.29** |
| Target 15% | 0.24 | 0.32 |
| Target 20% | 0.25 | 0.32 |
| 7A, no scaling | 0.07 | |

The plateau was the whole 12-month column, middle: **12 months, 12%**. That's exactly the same setting the 1927-1975 training picked, so the setting itself is stable.

| Test 2019-2026 | Sharpe | CAGR | Max drawdown |
|---|---|---|---|
| **7B. + volatility scaling** | **0.29** | 6.0% | **-23.1%** |
| 7A. Long/short | 0.18 | 2.5% | -64.7% |
| US stock market | **0.85** | **16.9%** | -24.8% |

Volatility scaling still helped a lot (drawdown -64.7% down to -23.1%), but stock momentum itself was weak in these years. So on a fair comparison this strategy lost to the market, and to my dual momentum (1.07 on the same months). The market Sharpe here (0.85) is higher than SPY's 0.79 on my front page because this is Ken French's whole US market with monthly data, not SPY with daily data, so the two numbers aren't directly comparable.

## Long run: 100 years

![Stock momentum long/short](../../reports/stock_momentum/long_short.png)

| Aug 1928 to Sep 2026 | Sharpe | CAGR | Max drawdown | Worst month |
|---|---|---|---|---|
| **7B. Long/short + volatility scaling** | **0.77** | **13.8%** | **-32.0%** | **-21.4%** |
| 7A. Long/short | 0.49 | 12.8% | -95.5% | -77.7% |
| US stock market | 0.44 | 10.1% | -83.7% | -28.7% |

The whole-period numbers for 7B include the training years it was tuned on, so the test table below is the fair one.

## Vs my other strategies

It isn't directly comparable: different data (individual stocks, not ETFs), different period, no costs. But it fills the gap my beta-control test found. With 7 ETFs, taking the market out of dual momentum left a Sharpe of only 0.21. With thousands of stocks, a market-neutral momentum strategy has a Sharpe of 0.49 on its own, because it's making many small bets at once instead of a few big ones.

Its correlation with the stock market was **-0.36**, so it tends to make money when stocks don't. That's what makes it a real hedge, unlike my other strategies, which all hold stocks in good times.

## How it works

**Data.** Ken French sorts every NYSE, AMEX and NASDAQ stock each month by its return from 12 months ago to 1 month ago (skipping the last month, because very short-term returns tend to reverse) into 10 groups, value-weighted. It includes companies that later went bust, so there's no survivorship bias. I didn't download thousands of stocks from Yahoo because Yahoo only has companies that still exist, which would make the past winners look much better than they really were.

**7A.** Long the top group (winners), short the bottom group (losers). A long/short costs nothing to set up, so the return is cash plus winners minus losers.

**7B.** Same, but every month the position is scaled by min(1, target volatility ÷ the long/short's volatility over the previous months). When it gets jumpy it shrinks, and the rest sits in cash. No leverage.

## How I chose the settings, and why

I wrote everything into `config.py` before downloading the data.

**7A has no settings.** It's French's sorting, nothing changed by me.

**7B: target volatility and window.** Grid: target 10/12/15/20% × volatility over the last 6 or 12 months. Training 1927 to 1975, test 1976 to 2026. Pick the middle of the plateau, and only test it if it beats 7A on training.

| Training 1927-1975, Sharpe | 6 months | 12 months |
|---|---|---|
| Target 10% | 0.79 | **0.86** |
| Target 12% | 0.79 | **0.84** |
| Target 15% | 0.77 | **0.81** |
| Target 20% | 0.75 | 0.75 |
| 7A, no scaling | 0.50 | |

- Every setting beat 7A (0.75 to 0.86 vs 0.50).
- The plateau (within 0.05 of the best) was the 12-month column at 10, 12 and 15%. Its middle: **12 months, 12%**.
- Why it works: momentum crashes happen when the market is very jumpy, right after a big fall, so a volatility rule cuts the position just before the worst months.

## Training vs test (100-year split)

| | Training 1927-1975 | Test 1976-2026 |
|---|---|---|
| Sharpe, 7B | 0.84 | **0.71** |
| Sharpe, 7A | 0.50 | 0.48 |
| Sharpe, stock market | | 0.56 |
| Max drawdown, 7B | | **-28.9%** |
| Max drawdown, 7A | -95.5% | -80.8% |
| Max drawdown, stock market | | -50.3% |

The test Sharpe was lower than training, but it still beat both the plain long/short and the stock market, with about a third of the long/short's drawdown.

## Full results

**Momentum crashes: the worst years for the plain long/short**

| Year | 7A | 7B | Stock market |
|---|---|---|---|
| 1932 | -88.0% | **-18.9%** | -9.6% |
| 2009 | -74.0% | **-21.9%** | 28.5% |
| 1938 | -35.6% | **-9.1%** | 28.2% |
| 2021 | -33.0% | **-8.0%** | 23.9% |
| 1933 | -29.1% | **+0.7%** | 56.4% |

Every one of them came right after a big fall, when the market bounced: the losers the strategy was short bounced the hardest. That's the same thing that makes my ETF strategies slow at the bottom, just much more violent because here the losers are shorted, not just avoided. 1932 and 1933 are in the training period, 2009 and 2021 in the test.

**Every 20 years**

| Years | Sharpe 7A | Sharpe 7B | Sharpe market | Max drawdown 7B |
|---|---|---|---|---|
| 1928-1947 | 0.26 | **0.54** | 0.26 | -32.0% |
| 1948-1967 | 1.11 | **1.14** | 0.98 | -16.8% |
| 1968-1987 | 0.97 | **1.05** | 0.18 | -17.6% |
| 1988-2007 | 0.68 | **0.92** | 0.57 | -21.1% |
| 2008-2026 | 0.14 | 0.29 | **0.67** | -28.9% |

Source: `reports/stock_momentum/results.md`.

## Strengths

- **Market neutral.** Correlation -0.36 with stocks, so it can make money in years the market doesn't.
- **100 years, no survivorship bias.** Built from every listed stock, dead ones included.
- **Volatility scaling fixes the crashes.** 2009 went from -74.0% to -21.9%, out of sample.

## Limitations

- **No trading costs.** Stock momentum changes a large part of its holdings every month, and shorting costs money too. Real results would be clearly lower. French's data doesn't give me the turnover, so I can't estimate it properly.
- **Weak since 2008.** On the same periods as my other strategies, the test Sharpe was 0.29 vs the market's 0.85. Momentum in US stocks has been much weaker in the last 20 years, maybe because so many funds now trade it.
- **I can't trade French's portfolios directly.** They're research portfolios. To trade this I'd need real stock-level data (CRSP, through the NUS Business School database) and would have to handle shorting, borrow fees and costs myself.

## Reflection

I wanted to see if momentum could work as a real hedge-fund strategy, not only as a way to time the market. With ETFs it couldn't: once the market was taken out, almost nothing was left. With thousands of stocks it can, because there are many more independent bets.

But when I tested it on the same years as my other strategies, it lost clearly to the market. An edge that was strong for 80 years can fade, so a 100-year backtest isn't a promise about the next 10.

The more interesting lesson was the crashes. The plain version lost 88% in 1932 and 74% in 2009, enough to wipe out anyone running it. The same simple idea I used in strategy 6, hold less when things get jumpy, cut those to about -20%. Across this whole project, **managing how much risk you hold turned out to matter more than finding a better signal.**

## Files

```
data/download_french.py                  Ken French's data (momentum deciles, industries, factors)
strategies/stock_momentum/long_short.py  7A and 7B: whole period, every 20 years, training grid, test, crashes, chart
```

Run from the project folder:

```bash
python3 data/download_french.py
python3 strategies/stock_momentum/long_short.py
```

<!-- checks:start -->
## Is it luck? (proof checks)

Sharpe ratios on Ken French's monthly data, before trading costs. Confidence = share of 5000 made-up histories where this strategy beat the market. [How the checks work](../../checks/README.md).

| | 1927-2008 | Training | Test | Confidence, test (8 yrs) | Confidence, 1992-2026 (34 yrs) | Confidence, 1927-2026 (99 yrs) | 20-year blocks won |
|---|---|---|---|---|---|---|---|
| 7A. Long/short | 0.59 | 0.07 | 0.18 | 13% | 15% | 60% | 3 of 5 |
| 7B. Long/short + volatility scaling | 0.89 | 0.29 | 0.29 | 19% | 33% | 98% | 4 of 5 |
| US stock market | 0.39 | 0.57 | 0.85 |  |  |  |  |
<!-- checks:end -->
