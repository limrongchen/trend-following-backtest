# Dropped Experiment: Stock Momentum Long/Short (was Strategy 7)

**I dropped this one.** It has been weak since 2008 (test Sharpe 0.29 vs the market's 0.85), so it isn't one of my strategies anymore. I'm keeping the page because what it taught me about momentum crashes and volatility scaling is still useful. [Back to the main page](../../README.md#dropped-experiments)

Every month, buy the 10% of US stocks that went up the most over the past year and short the 10% that went down the most. It's market neutral: it doesn't need the market to go up. Two versions: **7A** is the plain long/short, **7B** adds volatility scaling, which makes the position smaller when it gets jumpy.

**Headline result:** on the same periods as my other strategies (settings picked on 2008-2018, test 2019-2026), 7B had a test Sharpe of only **0.29**, far below the US stock market's 0.85. But it behaves completely differently from the market: it **made money in every crash** (2008 crash +19.0%, COVID +12.6%, 2022 +30.1%) and lost when the market bounced back. Over 100 years it beat the market clearly, but almost all of that came before 2008. All results are before trading costs.

## Big picture: vs the US stock market

![Stock momentum, test period](../../reports/stock_momentum/test_period.png)

| Test 2019-2026 | Sharpe | CAGR | Max drawdown |
|---|---|---|---|
| **7B. + volatility scaling** | 0.29 | 6.0% | **-23.1%** |
| 7A. Long/short | 0.18 | 2.5% | -64.7% |
| US stock market | **0.85** | **16.9%** | -24.8% |

It lost clearly to the market in these years. Volatility scaling still did its job: the worst drop went from -64.7% to -23.1%. The market here is Ken French's whole US market with monthly data, so its Sharpe (0.85) is a bit different from SPY's 0.79 on my front page.

## Vs my other strategies

| Test 2019-2026 | Sharpe | CAGR | Max drawdown | Holds stocks when the market rises? |
|---|---|---|---|---|
| 1A. Dual momentum | **1.07** | **14.9%** | **-12.8%** | yes, when they trend up |
| 6. Volatility-scaled 60/40 | 0.99 | 13.1% | -14.6% | yes, always some |
| **7B. Stock momentum long/short** | 0.29 | 6.0% | -23.1% | no, market neutral |

Not directly comparable (individual stocks instead of ETFs, monthly, before costs), but the difference is clear: my other strategies all make their money by holding stocks in good times. Strategy 7 doesn't. Its correlation with the stock market over 100 years was **-0.36**, so it tends to make money when stocks don't. My [beta-control test](../dual_momentum/#where-does-the-edge-come-from-a-beta-control-test) found that dual momentum has almost nothing left once the market is taken out (Sharpe 0.21). This is what a momentum strategy with the market taken out looks like when it has thousands of stocks to choose from.

## How it works

**Data.** Ken French sorts every NYSE, AMEX and NASDAQ stock each month by its return from 12 months ago to 1 month ago into 10 groups, value-weighted. The last month is skipped because very short-term returns tend to reverse. It includes companies that later went bust, so there's no survivorship bias. I didn't download thousands of stocks from Yahoo because Yahoo only has companies that still exist, which would make past winners look much better than they really were.

At the end of every month:

1. **Long the top group** (the winners of the past year).
2. **Short the bottom group** (the losers).
3. **7B only: scale the position** by min(1, 12% ÷ the long/short's volatility over the last 12 months). The rest sits in cash. No leverage.
4. **Hold for the next month.**

A long/short costs nothing to set up, so the return is cash + winners - losers.

Example for 7B: if the long/short moved around 24% a year over the last 12 months, the position is 12/24 = half size. If it moved 10%, 12/10 is more than 1, so it stays at full size.

## How I chose the settings, and why

I wrote everything into `config.py` before downloading the data.

**7A has no settings.** It's French's sorting, nothing changed by me.

**7B: target volatility and window.** Grid: target 10/12/15/20% × volatility over the last 6 or 12 months. Pick the middle of the plateau, and only test it if it beats 7A on training. Same split as my other strategies: training Jun 2008 to Dec 2018.

| Training 2008-2018, Sharpe | 6 months | 12 months |
|---|---|---|
| Target 10% | 0.25 | 0.29 |
| Target 12% | 0.24 | **0.29** |
| Target 15% | 0.24 | 0.32 |
| Target 20% | 0.25 | 0.32 |
| *7A, no scaling* | *0.07* | |

What I saw:
- **Every setting beat 7A** (0.24 to 0.32 vs 0.07).
- **12 months was better than 6 at every target.** The plateau was the whole 12-month column, so I took its middle: **12 months, 12%**.
- **The same setting won on a completely different period.** Before I moved everything to one split, I ran this grid on a 100-year split (training 1927-1975). It picked 12 months, 12% too (Sharpe 0.84 there). So the setting itself is stable, even though the edge isn't.

Why volatility scaling helps so much here: momentum crashes happen when the market is very jumpy, right after a big fall, so a volatility rule shrinks the position just before the worst months. This is a known result in research on momentum crashes.

## Training vs test

| | Training 2008-2018 | Test 2019-2026 |
|---|---|---|
| Sharpe, 7B | 0.29 | 0.29 |
| CAGR, 7B | 3.6% | 6.0% |
| Max drawdown, 7B | -28.9% | -23.1% |
| *Sharpe, 7A* | *0.07* | *0.18* |
| *Sharpe, US stock market* | *0.57* | *0.85* |

The test looked just like training: weak. Unlike my ETF strategies, where the test was better than training, this one didn't lose its edge in the test. It just didn't have much of one in either period.

## Full results

Numbers are before trading costs. Sharpe is measured on returns above cash. Source: `reports/stock_momentum/results.md`.

**Test period, yearly returns**

| Year | 7B | 7A | US stock market |
|---|---|---|---|
| 2019 | 1.4% | -0.9% | **30.6%** |
| 2020 | 1.1% | -18.3% | **24.1%** |
| 2021 | -8.0% | -33.0% | **23.9%** |
| 2022 | 30.1% | **51.8%** | -19.9% |
| 2023 | -11.8% | -21.6% | **26.7%** |
| 2024 | 19.9% | **45.5%** | 25.0% |
| 2025 | -3.3% | -9.9% | **17.5%** |
| 2026 (to Sep) | 25.6% | **43.3%** | 11.9% |

**Key events** (whole months, because the data is monthly)

| Event | 7B | 7A | US stock market |
|---|---|---|---|
| 2008 crash (Sep 08 to Feb 09) | 19.0% | **56.6%** | -41.6% |
| 2009 rebound (Mar to Dec 09) | -27.0% | -77.8% | **55.7%** |
| 2015-16 choppy market (Jun 15 to Jan 16) | 22.6% | **52.5%** | -8.9% |
| COVID crash (Feb to Mar 20) | 12.6% | **28.3%** | -20.2% |
| 2022 inflation year | 30.1% | **51.8%** | -19.9% |
| 2023 AI rally | -11.8% | -21.6% | **26.7%** |

It made money in every crash and lost in every rebound, the exact opposite of the market. In a crash the losers it's short fall the most. In a rebound those same losers bounce the most.

**Long run: 100 years (extra check)**

![Stock momentum long/short, 100 years](../../reports/stock_momentum/long_short.png)

| Aug 1928 to Sep 2026 | Sharpe | CAGR | Max drawdown | Worst month |
|---|---|---|---|---|
| **7B. + volatility scaling** | **0.77** | **13.8%** | **-32.0%** | **-21.4%** |
| 7A. Long/short | 0.49 | 12.8% | -95.5% | -77.7% |
| US stock market | 0.44 | 10.1% | -83.7% | -28.7% |

The shaded part of the chart is the test of the 100-year split (1976-2026), where 7B had a Sharpe of 0.71 vs the market's 0.56.

**Every 20 years**

| Years | Sharpe 7A | Sharpe 7B | Sharpe market | Max drawdown 7B |
|---|---|---|---|---|
| 1928-1947 | 0.26 | **0.54** | 0.26 | -32.0% |
| 1948-1967 | 1.11 | **1.14** | 0.98 | -16.8% |
| 1968-1987 | 0.97 | **1.05** | 0.18 | -17.6% |
| 1988-2007 | 0.68 | **0.92** | 0.57 | -21.1% |
| 2008-2026 | 0.14 | 0.29 | **0.67** | -28.9% |

It beat the market in every 20-year block until 2008, then lost clearly.

**Momentum crashes: the worst years for 7A**

| Year | 7A | 7B | US stock market |
|---|---|---|---|
| 1932 | -88.0% | **-18.9%** | -9.6% |
| 2009 | -74.0% | **-21.9%** | 28.5% |
| 1938 | -35.6% | **-9.1%** | 28.2% |
| 2021 | -33.0% | **-8.0%** | 23.9% |
| 1933 | -29.1% | **+0.7%** | 56.4% |

Every one came right after a big fall, when the market bounced and the shorted losers bounced the hardest. Volatility scaling cut each of them to about a fifth.

## Strengths

- **A real crash hedge.** It made money in the 2008 crash, COVID and 2022, when my other strategies and the market lost.
- **Market neutral.** Correlation -0.36 with stocks over 100 years.
- **100 years, no survivorship bias.** Built from every listed stock, dead ones included.
- **Volatility scaling fixes its own crashes.** 2009 went from -74.0% to -21.9%.

## Limitations

- **Weak since 2008.** Test Sharpe 0.29 vs the market's 0.85, and training wasn't better. Momentum in US stocks has been much weaker in the last 20 years, maybe because so many funds now trade it.
- **No trading costs.** Stock momentum changes a large part of its holdings every month, and shorting costs money too. Real results would be clearly lower. French's data doesn't give me the turnover, so I can't estimate it properly.
- **I can't trade French's portfolios directly.** They're research portfolios. To trade this I'd need stock-level data (CRSP, through the NUS Business School database) and would have to handle shorting, borrow fees and costs myself.
- **Monthly data.** My other strategies use daily data, so the numbers aren't exactly comparable.

## Reflection

I wanted to see if momentum could work as a real hedge-fund strategy, not only as a way to time the market. With ETFs it couldn't: once the market was taken out, almost nothing was left. With thousands of stocks it can, because there are many more independent bets.

But on the same years as my other strategies it lost clearly to the market. An edge that was strong for 80 years can fade, so a 100-year backtest isn't a promise about the next 10. What it does still do is make money in crashes, which is exactly when everything else I built loses. So I see it less as a strategy to run alone and more as something to hold next to the others.

The biggest lesson was the crashes. The plain version lost 88% in 1932 and 74% in 2009, enough to wipe out anyone running it. The same simple idea I used in strategy 6, hold less when things get jumpy, cut those to about -20%. Across this whole project, **managing how much risk you hold turned out to matter more than finding a better signal.**

## Files

```
data/download_french.py                  Ken French's data (momentum deciles, industries, factors)
strategies/stock_momentum/long_short.py  7A and 7B: training grid, test, yearly returns, key events, 100 years, charts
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
