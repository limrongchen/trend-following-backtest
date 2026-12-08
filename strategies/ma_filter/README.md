# Strategy 2: Moving-Average Filter

Each ETF has its own seat. Every month I check if its price is above its 10-month average. If yes, it keeps its seat. If no, that seat goes to cash.

**Headline result:** the smallest drop of any strategy I tested. Its worst drawdown on the test period (2019 to 2026) was **-7.1%**, while the S&P 500's was -33.7%. Its Sharpe (0.85) was a bit higher than the S&P 500's (0.79).

## Big picture: vs S&P 500 and 60/40

![MA filter vs benchmarks](../../reports/ma_filter/ma_vs_benchmarks.png)

| Test 2019-2026 | Sharpe | CAGR | Max drawdown |
|---|---|---|---|
| **MA filter** | **0.85** | 8.8% | **-7.1%** |
| S&P 500 (SPY) | 0.79 | **17.2%** | -33.7% |
| 60/40 | 0.71 | 10.7% | -21.2% |

It makes half of what the S&P 500 makes, but its worst drop is about a fifth. It's the "sleep well at night" option.

## Vs my other strategies

![MA filter vs dual momentum](../../reports/ma_filter/ma_vs_dualmom.png)

| Test 2019-2026 | Sharpe | CAGR | Volatility | Max drawdown |
|---|---|---|---|---|
| 1. Dual momentum | **1.07** | **14.9%** | 11.1% | -12.8% |
| **2. MA filter** | 0.85 | 8.8% | **7.1%** | **-7.1%** |

Dual momentum makes more because it always keeps 4 seats invested in the strongest ETFs. The MA filter often sits partly in cash, so it makes less but falls less.

## How it works

Same pool as dual momentum: SPY, QQQ, EFA, TLT, IEF, GLD, DBC, and cash (BIL). This idea comes from Meb Faber's 2007 paper.

At the end of every month:

1. **Check each of the 7 ETFs.** Is the price above its average price over the last 10 months?
2. **Every ETF has a fixed seat of 1/7.**
3. **Above the average: it keeps its seat. Below: that seat goes to BIL.**
4. **Trade on the first trading day of the next month.**

Example: closes of 100, 102, 105, 103, 108, 110, 107, 112, 115, 98 give an average of 106. The latest close is 98, below 106, so that ETF's seat goes to cash.

So if only 3 ETFs are above their average, I'm 3/7 invested and 4/7 in cash. There's no ranking and no "top N". The market decides how much I hold.

The big difference from dual momentum: dual momentum always picks 4 winners, even in a bad market. Here, if everything is falling, I can be 100% cash.

## How I chose the settings, and why

Same rules as before: choose on training (Jun 2008 to Dec 2018) only, lock, then run the test once.

I tested 2 things:
- **How long the average is:** 6, 8, 10 or 12 months.
- **How to split the money.** Method 1 "equal": split equally among the ETFs above their average. Method 2 "seats": each ETF has a fixed 1/7 seat, and empty seats go to cash.

**Sharpe on training (0.1% cost):**

| Average length | Method 1 equal | Method 2 seats |
|---|---|---|
| 6 months | 0.49 | **0.56** |
| 8 months | 0.47 | 0.50 |
| 10 months | 0.43 | 0.48 |
| 12 months | 0.46 | 0.50 |

**Max drawdown on training:**

| Average length | Method 1 equal | Method 2 seats |
|---|---|---|
| 6 months | -28.2% | -11.9% |
| 8 months | -18.1% | **-8.9%** |
| 10 months | -19.6% | -9.2% |
| 12 months | -19.3% | -9.8% |

What I saw:
- **Method 2 won in every row.** And its drawdown was about half. Why: with Method 1, if only 1 ETF is above its average, I put 100% into that one. That's exactly when the market is bad, so being concentrated then is dangerous. Method 2 keeps that seat small and holds the rest in cash.
- **The average length didn't matter much** (0.48 to 0.56). No cliff, so the strategy isn't depending on one lucky number.

I chose **10 months, Method 2.** 6 months was the highest, but it's at the edge of what I tested, and its drawdown was the worst of the four. 10 months is in the middle and it's Faber's original setting, so I'm not the one picking it from my own data. That was 8 tests.

## Training vs test

| | Training 2008-2018 | Test 2019-2026 |
|---|---|---|
| Sharpe | 0.48 | 0.85 |
| CAGR | 3.3% | 8.8% |
| Max drawdown | -9.2% | -7.1% |

The return more than doubled in the test. A big reason is cash. From 2009 to 2015 cash paid almost nothing, so every empty seat earned 0%. From 2023, cash paid about 4 to 5%, so the empty seats were actually making money. This strategy depends a lot on what cash pays.

## Full results

Numbers include 0.1% cost on every trade. Sharpe is measured on returns above cash. Source: `reports/ma_filter/summary.md`.

**Test period, yearly returns**

| Year | MA filter | SPY | 60/40 |
|---|---|---|---|
| 2019 | 9.3% | 31.1% | 21.7% |
| 2020 | 13.0% | 18.3% | 16.7% |
| 2021 | 10.8% | 28.7% | 15.1% |
| 2022 | **-3.7%** | -18.2% | -16.6% |
| 2023 | 6.1% | 26.2% | 16.8% |
| 2024 | 10.0% | 24.9% | 14.2% |
| 2025 | 15.2% | 17.7% | 13.9% |
| 2026 (to Sep) | 8.1% | 12.7% | 5.6% |

**Key events**

| Event | MA filter | SPY | 60/40 |
|---|---|---|---|
| 2008 crash (Sep 08 to Mar 09) | **+1.8%** | -46.4% | -27.7% |
| 2009 rebound (Mar to Dec 09) | 10.3% | **67.4%** | 35.3% |
| 2015-16 choppy market | -6.4% | -13.0% | **-5.4%** |
| COVID crash (Feb to Mar 20) | **-4.4%** | -33.7% | -18.7% |
| 2022 inflation year | **-3.7%** | -18.2% | -16.6% |
| 2023 AI rally | 6.1% | **26.2%** | 16.8% |

## Strengths

- **Smallest drops of anything I tested.** Of my final strategies, it lost the least in COVID and in 2022.
- **Each ETF is judged on its own.** It doesn't need to compare ETFs to each other, so one bad ETF doesn't push money into another.
- **It can go fully to cash.** When everything falls, it doesn't have to hold anything.
- **Two different rules agreed.** At the end of 2008, both this and dual momentum ended up in Treasuries and gold, using completely different rules. That makes me trust the trend idea more.

## Limitations

- **Low return when cash pays nothing.** From 2009 to 2015 it made only about 3 to 4% a year.
- **Lags strong bull markets even more than dual momentum,** because some seats sit in cash. In 2023 it made 6% while SPY made 26%.
- **Slow to come back after a crash,** same as dual momentum. In the 2009 rebound it made 10% while SPY made 67%.
- **One test period** with high cash rates, which helped this strategy a lot.

## Reflection

I thought the moving average would just be a weaker version of dual momentum. But it showed me something different. It doesn't try to pick the best ETFs at all. It only asks "is this one going up or not?" And it still had the smallest drops. So a lot of the protection doesn't come from picking winners, it comes from getting out of losers. (I tested this properly later in strategy 3.)

The Method 1 vs Method 2 test taught me that **how you split the money matters as much as the signal**. Same signal, same ETFs, but Method 1 had double the drawdown, just because it piled everything into the last ETF standing.

I also learned that this strategy's return depends on interest rates. The empty seats earn whatever cash pays. So when I compare training to test, I have to remember the test had much higher cash rates. It's not just that the strategy got better.

## Files

```
strategies/ma_filter/moving_average.py  is each ETF above its N-month average?
strategies/ma_filter/ma_filter.py       turn the signal into weights (Method 1 or 2)
strategies/ma_filter/ma_search.py       search on the training period
strategies/ma_filter/run_ma_test.py     locked settings on the test period
reports/strategy_summary.py             training vs test, yearly returns, key events
```

Run from the project folder:

```bash
python3 strategies/ma_filter/ma_search.py
python3 strategies/ma_filter/run_ma_test.py
python3 reports/strategy_summary.py
```

<!-- checks:start -->
## Is it luck? (proof checks)

Sharpe ratios. Each data set keeps one asset list for every period. Confidence = share of 5000 made-up histories where this strategy beat the market. [How the checks work, and the data behind them](../../checks/README.md).

| Data set | Older years | Training | Test | Confidence, test | Confidence, whole data set |
|---|---|---|---|---|---|
| Real ETFs (2008-2026) | | 0.48 | 0.85 | 56% | 57% |
| Stand-in funds (1992-2026) | 1.03 | 0.42 | 0.74 | 48% | 93% |
| 99 years (1927-2026) | 0.62 | 0.96 | 0.70 | 34% | 100% |
| *The market, same periods* | 0.43 / 0.40 | 0.47 / 0.46 / 0.57 | 0.79 / 0.77 / 0.85 | | |

This strategy beat the market in 5 of 5 20-year blocks since 1927. Market rows list stand-ins / 99 years for older years and ETFs / stand-ins / 99 years for training and test.
<!-- checks:end -->
