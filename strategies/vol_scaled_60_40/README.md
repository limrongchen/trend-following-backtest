# Strategy 6: 60/40 Hedge with Volatility Scaling

Strategy 5 (60% stocks, the 40% in whichever hedges are working) with one more rule: when the stock market gets jumpy, cut the stock part and hold cash instead. When it calms down, go back to 60%.

**Headline result:** better than a plain 60/40 in all three periods (Sharpe 0.63 vs 0.52 on 1992-2008, 0.66 vs 0.65 in training, 0.99 vs 0.71 in the test), and it lost less than strategy 5 in all 7 big selloffs (2008: -12.5% vs -29.2%).

## Big picture: vs S&P 500 and 60/40

![Strategy 6 in three periods](../../reports/vol_scaled_60_40/periods.png)

| Sharpe | Older data 1992-2008 | Training 2008-2018 | Test 2019-2026 |
|---|---|---|---|
| **6. Strategy 5 + volatility scaling** | **0.63** | **0.66** | **0.99** |
| 60/40 | 0.52 | 0.65 | 0.71 |
| S&P 500 | 0.43 | 0.47 | 0.79 |

## Vs my other strategies

| Test 2019-2026 | Sharpe | CAGR | Max drawdown |
|---|---|---|---|
| 1. Dual momentum | **1.07** | **14.9%** | **-12.8%** |
| **6. 60/40 hedge + volatility scaling** | 0.99 | 13.1% | -14.6% |
| 5. 60/40 with a momentum hedge | 0.98 | 15.2% | -19.6% |
| 2. MA filter | 0.85 | 8.8% | -7.1% |

## How it works

Strategy 5's problem was clear: in big crashes it lost about as much as a 60/40, because 60% stayed in stocks no matter what. So I needed to hold less stock when things get dangerous, without trying to predict the market.

**The rule.** Stock share = 60% × min(1, target volatility ÷ SPY's recent volatility). When SPY gets jumpy, the stock part shrinks and the cut goes to cash. When it calms down, it goes back to 60%. Never above 60%, so no leverage. The 40% hedge part is the same as strategy 5.

This works because volatility is easy to predict (a jumpy month is usually followed by another jumpy month), and big crashes happen when it's high. I tried volatility targeting once before on strategy 1 and it did nothing, because strategy 1 already sells stocks when their trend turns down. Strategy 5 never sells stocks, so here it has something to do.

## How I chose the settings, and why

I wrote the grid and the rule into `config.py` before running: target 10/12/15/18/20% × volatility measured over 21 or 63 trading days, max drawdown must be better than -25%, pick the middle of the plateau, and only go to the test if it beats strategy 5 on training.

| Training 2008-2018, Sharpe | 21 days | 63 days |
|---|---|---|
| Target 10% | 0.64 | 0.62 |
| Target 12% | 0.65 | 0.62 |
| **Target 15%** | **0.66** | 0.62 |
| Target 18% | 0.67 | 0.62 |
| Target 20% | 0.66 | 0.61 |
| Strategy 5, no scaling | 0.51 | |

- **Every setting beat strategy 5** (0.61 to 0.67 vs 0.51) and passed the -25% drawdown limit (strategy 5 was -34.2%).
- **21 days was better than 63 at every target**: crashes are fast, so the short window notices them earlier.
- The 21-day row is flat (0.64 to 0.67), so I took its middle: **21 days, 15% target**.

## Training vs test

| Sharpe | Older data 1992-2008 | Training 2008-2018 | Test 2019-2026 |
|---|---|---|---|
| **6. Strategy 5 + volatility scaling** | **0.63** | **0.66** | **0.99** |
| 5. Momentum hedge (no scaling) | 0.61 | 0.51 | 0.98 |
| 60/40 | 0.52 | 0.65 | 0.71 |

| Max drawdown | Older data | Training | Test |
|---|---|---|---|
| **6** | -25.3% | **-18.9%** | **-14.6%** |
| 5. Momentum hedge (no scaling) | -28.8% | -34.2% | -19.6% |
| 60/40 | **-24.0%** | -30.4% | -21.2% |

It beat the 60/40 in all three periods, which strategy 5 didn't. In the test its Sharpe was about the same as strategy 5 (0.99 vs 0.98), but with a smaller drop.

## Full results

**Selloffs:** it lost less than strategy 5 in all 7.

| Selloff | 6 | 5 | 60/40 |
|---|---|---|---|
| 2000-02 dot-com | **-18.1%** | -24.4% | -21.6% |
| 2008 crash | **-12.5%** | -29.2% | -27.7% |
| 2011 euro crisis | -10.7% | -14.1% | **-6.6%** |
| 2020 COVID | **-13.0%** | -19.1% | -18.7% |
| 2022 inflation | **-9.6%** | -13.1% | -20.7% |

Source: `reports/vol_scaled_60_40/results.md`.

## Strengths

- **Beat the 60/40 in all three periods**, including 1992-2008, which no setting had ever seen.
- **Smaller crashes without predicting anything.** It only reacts to how jumpy the market is, which is easy to measure.
- **Simple.** One extra rule on top of strategy 5.

## Limitations

- **Less return in calm bull markets.** less return in calm bull markets. In the test it made 13.1% a year vs 15.2% for strategy 5, because it was sometimes in cash when the market went up.
- **It still reacts after the fact.** Volatility is measured over the last 21 days and checked monthly, so the first days of a sudden crash still hit it.
- **Same hedge weakness as strategy 5.** Before the 2011 euro crisis it held commodities and gold, and still lost more than a 60/40 (-10.7% vs -6.6%).

To be honest about one thing: my run of the test was cut off while saving the chart, after the numbers had been saved. I ran it again only to save the chart, with the same locked settings, and the numbers came out identical.

## Reflection

Strategy 5 taught me that how much you lose in a crash depends on how much stock you hold, not on the hedge next to it. This strategy is the direct fix: hold less stock when the market is jumpy. It worked in every period I tested, and the same idea fixed the crashes of stock momentum in [strategy 7](../stock_momentum/). Controlling how much risk I hold turned out to matter more than any new signal I tried.

## Files

```
strategies/vol_scaled_60_40/vol_scaling.py   cut the stock part by min(1, target / recent volatility)
strategies/vol_scaled_60_40/train_search.py  target and window (training)
strategies/vol_scaled_60_40/run_test.py      all three periods, selloffs, chart (run once)
```

Run from the project folder (needs `python3 data/download_long.py` for 1992-2008):

```bash
python3 strategies/vol_scaled_60_40/train_search.py
python3 strategies/vol_scaled_60_40/run_test.py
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
