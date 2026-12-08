# Strategy 6: Volatility-Scaled 60/40

Strategy 5 (60% in SPY, the 40% in whichever hedges are working) with one more rule: when the stock market gets jumpy, cut the stock part and hold cash instead. When it calms down, go back to 60%.

**Headline result:** the same Sharpe as strategy 5 in the test (**0.99** vs 0.98) with a smaller worst drop (**-14.6%** vs -19.6%), and unlike strategy 5 it also beat the 60/40 in training (0.66 vs 0.65). In the 2008 crash it lost 12.5%, while strategy 5 lost 29.2%.

## Big picture: vs S&P 500 and 60/40

![Volatility-scaled 60/40 vs benchmarks](../../reports/vol_scaled_60_40/h6_vs_benchmarks.png)

| Test 2019-2026 | Sharpe | CAGR | Max drawdown |
|---|---|---|---|
| **6. Volatility-scaled 60/40** | **0.99** | 13.1% | **-14.6%** |
| S&P 500 (SPY) | 0.79 | **17.2%** | -33.7% |
| 60/40 | 0.71 | 10.7% | -21.2% |

It made more than the 60/40 with a smaller worst drop, and less than half of the S&P 500's worst drop.

## Vs my other strategies

![Volatility-scaled 60/40 vs momentum-hedged 60/40](../../reports/vol_scaled_60_40/h6_vs_h5.png)

| Test 2019-2026 | Sharpe | CAGR | Volatility | Max drawdown |
|---|---|---|---|---|
| 1A. Dual momentum | **1.07** | 14.9% | 11.1% | **-12.8%** |
| **6. Volatility-scaled 60/40** | 0.99 | 13.1% | **10.3%** | -14.6% |
| 5. Momentum-hedged 60/40 | 0.98 | **15.2%** | 12.6% | -19.6% |

Compared with strategy 5 it gives up about 2% a year to fall less. Compared with dual momentum it's close on every number, but gets there a different way: dual momentum sells stocks when their trend turns down, this one sells some when the market gets jumpy.

## How it works

At the end of every month:

1. **Start from strategy 5:** 60% SPY, 40% in the top 2 hedges that beat cash.
2. **Measure how jumpy SPY is:** its volatility over the last 21 trading days, as a yearly number.
3. **Stock share = 60% × min(1, 15% ÷ that volatility).** The cut goes to cash. Never above 60%, so no leverage.
4. **The 40% hedge part doesn't change.**
5. **Trade on the first trading day of the next month.**

Example: if SPY's volatility over the last 21 days is 30% a year, the stock share is 60% × 15/30 = 30%, and the other 30% goes to cash. If it's 12%, 15/12 is more than 1, so it stays at 60%.

Why this works: volatility is easy to predict (a jumpy month is usually followed by another jumpy month), and big crashes happen when it's high. I tried volatility targeting once on strategy 1 and it did nothing, because strategy 1 already sells stocks when their trend turns down. Strategy 5 never sells stocks, so here it has something to do.

## How I chose the settings, and why

Same rules as before: choose on training (Jun 2008 to Dec 2018) only, lock, then run the test once. I wrote the grid and the rule into `config.py` before running: target 10/12/15/18/20% × volatility measured over 21 or 63 trading days. The worst drop must be better than -25%, pick the middle of the plateau, and only go to the test if it beats strategy 5 on training.

**Sharpe on training (0.1% cost):**

| Target volatility | 21 days | 63 days |
|---|---|---|
| 10% | 0.64 | 0.62 |
| 12% | 0.65 | 0.62 |
| **15%** | **0.66** | 0.62 |
| 18% | 0.67 | 0.62 |
| 20% | 0.66 | 0.61 |
| *Strategy 5, no scaling* | *0.51* | |

What I saw:
- **Every setting beat strategy 5** (0.61 to 0.67 vs 0.51) and passed the -25% limit (strategy 5 was -34.2%).
- **21 days was better than 63 at every target.** Crashes are fast, so the short window notices them earlier.
- **The 21-day row is flat** (0.64 to 0.67), so the exact target doesn't matter much. I took its middle: **21 days, 15% target**.

## Training vs test

| | Training 2008-2018 | Test 2019-2026 |
|---|---|---|
| Sharpe | 0.66 | 0.99 |
| CAGR | 6.0% | 13.1% |
| Max drawdown | -18.9% | -14.6% |
| *60/40 Sharpe, same years* | *0.65* | *0.71* |

It beat the 60/40 in both periods, which strategy 5 didn't. One thing to be honest about: my run of the test was cut off while saving the chart, after the numbers had been saved. I ran it again only to save the chart, with the same locked settings, and the numbers came out identical.

## Full results

Numbers include 0.1% cost on every trade. Sharpe is measured on returns above cash. Source: `reports/vol_scaled_60_40/summary.md` and `reports/vol_scaled_60_40/results.md`.

**Test period, yearly returns**

| Year | Strategy 6 | Strategy 5 | SPY | 60/40 |
|---|---|---|---|---|
| 2019 | 20.4% | 23.9% | 31.1% | 21.7% |
| 2020 | 7.2% | 17.0% | 18.3% | 16.7% |
| 2021 | 20.6% | 20.8% | 28.7% | 15.1% |
| 2022 | **-7.3%** | -9.5% | -18.2% | -16.6% |
| 2023 | 14.8% | 15.7% | 26.2% | 16.8% |
| 2024 | 16.7% | 17.1% | 24.9% | 14.2% |
| 2025 | 18.6% | **21.8%** | 17.7% | 13.9% |
| 2026 (to Sep) | 12.9% | **14.3%** | 12.7% | 5.6% |

**Key events**

| Event | Strategy 6 | Strategy 5 | SPY | 60/40 |
|---|---|---|---|---|
| 2008 crash (Sep 08 to Mar 09) | **-12.5%** | -29.2% | -46.4% | -27.7% |
| 2009 rebound (Mar to Dec 09) | 23.3% | 40.9% | **67.4%** | 35.3% |
| 2015-16 choppy market | -6.2% | -5.7% | -13.0% | **-5.4%** |
| COVID crash (Feb to Mar 20) | **-13.0%** | -19.1% | -33.7% | -18.7% |
| 2022 inflation year | **-7.3%** | -9.5% | -18.2% | -16.6% |
| 2023 AI rally | 14.8% | 15.7% | **26.2%** | 16.8% |

**Big selloffs:** it lost less than strategy 5 in all 7.

| Selloff | Strategy 6 | Strategy 5 | 60/40 | S&P 500 |
|---|---|---|---|---|
| 1998 LTCM* | **-7.4%** | -9.1% | -9.4% | -18.8% |
| 2000-02 dot-com* | **-18.1%** | -24.4% | -21.6% | -47.4% |
| 2008 crash | **-12.5%** | -29.2% | -27.7% | -46.4% |
| 2011 euro crisis | -10.7% | -14.1% | **-6.6%** | -18.6% |
| 2020 COVID | **-13.0%** | -19.1% | -18.7% | -33.7% |
| 2022 inflation | **-9.6%** | -13.1% | -20.7% | -24.5% |
| 2025 April | -10.9% | -12.7% | **-10.6%** | -18.8% |

\* Before ETFs existed: stand-in index funds, without gold ([check 2](../../checks/2_stand_in_funds_1992_2026.md)).

## Strengths

- **Smaller crashes without predicting anything.** It only reacts to how jumpy the market is, which is easy to measure.
- **Beat the 60/40 in training and in the test**, which strategy 5 didn't.
- **Simple.** One extra rule on top of strategy 5.

## Limitations

- **Less return when the market bounces back fast.** In 2020 it made 7.2% while strategy 5 made 17.0%: it cut stocks in the COVID crash and was still partly in cash for the rebound.
- **It still reacts after the fact.** Volatility is measured over the last 21 days and checked monthly, so the first days of a sudden crash still hit it.
- **Same hedge weakness as strategy 5.** Before the 2011 euro crisis it held commodities and gold, and still lost more than a 60/40 (-10.7% vs -6.6%).

## Reflection

Strategy 5 taught me that how much you lose in a crash depends on how much stock you hold, not on the hedge next to it. This strategy is the direct fix: hold less stock when the market is jumpy. It worked in every period I tested, and the same idea fixed the crashes of [stock momentum long/short](../stock_momentum/), an experiment I later dropped. Controlling how much risk I hold turned out to matter more than any new signal I tried.

## Files

```
strategies/vol_scaled_60_40/vol_scaling.py   cut the stock part by min(1, target / recent volatility)
strategies/vol_scaled_60_40/train_search.py  target and window (training)
strategies/vol_scaled_60_40/run_test.py      selloffs, chart (run once)
reports/strategy_summary.py                  training vs test, yearly returns, key events
reports/plot_results.py                      the charts on this page
```

Run from the project folder:

```bash
python3 strategies/vol_scaled_60_40/train_search.py
python3 strategies/vol_scaled_60_40/run_test.py
python3 reports/strategy_summary.py
python3 reports/plot_results.py
```

<!-- checks:start -->
## Is it luck? (proof checks)

Sharpe ratios. Each data set keeps one asset list for every period. Confidence = share of 5000 made-up histories where this strategy beat the market. [How the checks work, and the data behind them](../../checks/README.md).

| Data set | Older years | Training | Test | Confidence, test | Confidence, whole data set |
|---|---|---|---|---|---|
| Real ETFs (2008-2026) | | 0.66 | 0.99 | 83% | 92% |
| Stand-in funds (1992-2026) | 0.66 | 0.61 | 1.01 | 91% | 99% |
| 99 years (1927-2026) | 0.51 | 0.91 | 1.03 | 92% | 100% |
| *The market, same periods* | 0.43 / 0.40 | 0.47 / 0.46 / 0.57 | 0.79 / 0.77 / 0.85 | | |

This strategy beat the market in 4 of 5 20-year blocks since 1927. Market rows list stand-ins / 99 years for older years and ETFs / stand-ins / 99 years for training and test.
<!-- checks:end -->
