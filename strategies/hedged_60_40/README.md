# Strategy 5: Momentum-Hedged 60/40

60% in SPY (the S&P 500) all the time, like a normal 60/40. But the other 40% isn't always bonds. Every month it goes to the 2 hedges that are going up the most, out of long Treasuries (TLT), mid Treasuries (IEF), gold (GLD) and commodities (DBC). If a hedge isn't beating cash, its part sits in cash.

**Headline result:** in the test period (2019 to 2026) it beat a plain 60/40 on every number: Sharpe **0.98** vs 0.71, **15.2%** a year vs 10.7%, worst drop -19.6% vs -21.2%. Its best year was 2022, when bonds fell together with stocks (-9.5% vs -16.6%). But in training (2008 to 2018) it lost to the 60/40 (0.51 vs 0.65).

## Big picture: vs S&P 500 and 60/40

![Momentum-hedged 60/40 vs benchmarks](../../reports/hedged_60_40/h5_vs_benchmarks.png)

| Test 2019-2026 | Sharpe | CAGR | Max drawdown |
|---|---|---|---|
| **5. Momentum-hedged 60/40** | **0.98** | 15.2% | **-19.6%** |
| S&P 500 (SPY) | 0.79 | **17.2%** | -33.7% |
| 60/40 | 0.71 | 10.7% | -21.2% |

It made almost as much as the S&P 500 with about 60% of its worst drop. Against the 60/40 it made 4.5% more a year with a similar drop, because the 40% wasn't stuck in bonds when bonds were falling.

## Vs my other strategies

![Momentum-hedged 60/40 vs dual momentum](../../reports/hedged_60_40/h5_vs_dualmom.png)

| Test 2019-2026 | Sharpe | CAGR | Volatility | Max drawdown |
|---|---|---|---|---|
| 1A. Dual momentum | **1.07** | 14.9% | **11.1%** | **-12.8%** |
| **5. Momentum-hedged 60/40** | 0.98 | **15.2%** | 12.6% | -19.6% |

Similar return, but a different kind of strategy. Dual momentum can leave the stock market completely, so it falls much less in crashes (COVID: -6.4% vs -19.1%). Strategy 5 always keeps 60% in stocks, so it keeps up better when the market bounces back (2009 rebound: +40.9% vs +11.2%). It's for someone who wants to stay invested and only make the bond part smarter.

## How it works

At the end of every month:

1. **Stocks: 60% in SPY.** This never changes.
2. **Score each hedge** (TLT, IEF, GLD, DBC): the average of its 3, 6 and 12-month returns, the same score as strategy 1.
3. **Pick the top 2**, 20% each.
4. **Check against cash.** If a pick scores lower than cash (BIL), its 20% goes to BIL.
5. **Trade on the first trading day of the next month.**

Example: in 2022 bonds were falling, so neither TLT nor IEF made the top 2. During that selloff (January to October) it held on average 18% commodities, 8% gold, 14% cash and no bonds at all.

## How I chose the settings, and why

The idea came from my [hedge analysis](../../checks/4_cross_asset_hedges.md): since 1986, stocks and long Treasuries only moved in opposite directions from about 2000 to 2021. A 60/40 assumes bonds are always the hedge. I wanted a 60/40 that checks which hedge is working instead.

Same rules as before: choose on training (Jun 2008 to Dec 2018) only, lock, then run the test (Jan 2019 to Sep 2026) once.

**What I fixed in advance, and why:**

| Choice | Why |
|---|---|
| **60% SPY, 40% hedge** | Same split as a normal 60/40. That way the only difference from the benchmark is how the hedge is chosen, so any gap comes from that. |
| **TLT, IEF, GLD, DBC as hedges** | They're the non-stock assets already in my strategy 1 pool, and each one protected in a different kind of crash in my hedge analysis: long Treasuries in growth scares (2000-02, 2008), mid Treasuries with less rate risk, gold in 2008 and 2018, commodities in the 1990 oil shock and 2022. |
| **3/6/12-month score** | Already chosen for strategy 1 on this same training period. I reused it instead of searching again. |
| **Cash check** | If nothing is going up, cash is the safest hedge. This rule is what kept it out of bonds in 2022. |

**What I chose on training: how many hedges to hold.**

| Training 2008-2018 | Sharpe | CAGR | Max drawdown |
|---|---|---|---|
| Top 1 | 0.55 | 6.7% | -36.7% |
| Top 2 | 0.51 | 5.9% | -34.2% |
| Top 3 | 0.51 | 5.7% | -33.6% |
| Top 4 | 0.52 | 5.8% | -33.3% |
| 60/40 (fixed bonds) | **0.65** | **7.0%** | **-30.4%** |

What I saw:
- **All four are within 0.05 of each other**, way inside the noise, so I took the middle: **top 2** (20% each).
- **Every setting lost to the plain 60/40 in training.** 2008 to 2018 had falling rates, so bonds were the best hedge almost the whole time, and switching away from them only cost money. With my other strategies, losing to the benchmark in training would have stopped me from running the test. Here I had already seen the test before adding this training step (my first version fixed top 2 without testing 1, 3 or 4), so I'm keeping it, but as a trade-off, not as a better 60/40.

**What I also tried: picking hedges by correlation.** "Which hedge is working" could also mean "which one doesn't move with stocks". So I locked a second version at the same time: hold the 2 hedges with the lowest correlation to SPY over the last 3 months. It made almost no difference, because for most of the last 20 years the asset least correlated with stocks was bonds, so it mostly just held bonds. To be honest: both versions were fixed before running, but choosing the momentum version happened after I saw the results.

## Training vs test

| | Training 2008-2018 | Test 2019-2026 |
|---|---|---|
| Sharpe | 0.51 | 0.98 |
| CAGR | 5.9% | 15.2% |
| Max drawdown | -34.2% | -19.6% |
| *60/40 Sharpe, same years* | *0.65* | *0.71* |

It lost to the 60/40 in training and won in the test. That fits the hedge analysis: it loses when bonds are a good hedge (falling rates, 2008-2018), and wins when they aren't (inflation in 2022).

## Full results

Numbers include 0.1% cost on every trade. Sharpe is measured on returns above cash. Source: `reports/hedged_60_40/summary.md` and `reports/hedged_60_40/results.md`.

**Test period, yearly returns**

| Year | Strategy 5 | SPY | 60/40 |
|---|---|---|---|
| 2019 | 23.9% | 31.1% | 21.7% |
| 2020 | 17.0% | 18.3% | 16.7% |
| 2021 | 20.8% | 28.7% | 15.1% |
| 2022 | **-9.5%** | -18.2% | -16.6% |
| 2023 | 15.7% | 26.2% | 16.8% |
| 2024 | 17.1% | 24.9% | 14.2% |
| 2025 | **21.8%** | 17.7% | 13.9% |
| 2026 (to Sep) | **14.3%** | 12.7% | 5.6% |

**Key events**

| Event | Strategy 5 | SPY | 60/40 |
|---|---|---|---|
| 2008 crash (Sep 08 to Mar 09) | -29.2% | -46.4% | **-27.7%** |
| 2009 rebound (Mar to Dec 09) | 40.9% | **67.4%** | 35.3% |
| 2015-16 choppy market | -5.7% | -13.0% | **-5.4%** |
| COVID crash (Feb to Mar 20) | -19.1% | -33.7% | **-18.7%** |
| 2022 inflation year | **-9.5%** | -18.2% | -16.6% |
| 2023 AI rally | 15.7% | **26.2%** | 16.8% |

**What it held during each selloff (%)**

| Selloff | Stocks | Long Treasuries | Mid Treasuries | Gold | Commodities | Cash |
|---|---|---|---|---|---|---|
| 2000-02 dot-com* | 60 | 14 | 11 | | 11 | 3 |
| 2008 crash | 60 | 18 | 10 | 8 | 5 | 0 |
| 2011 euro crisis | 60 | 3 | 0 | 20 | 17 | 0 |
| 2020 COVID | 60 | 20 | 0 | 20 | 0 | 0 |
| 2022 inflation | 60 | 0 | 0 | 8 | 18 | 14 |

\* Before ETFs existed: stand-in index funds, without gold ([check 2](../../checks/2_stand_in_funds_1992_2026.md)).

## Strengths

- **It handles inflation selloffs.** In 2022 bonds and stocks fell together. The 60/40 lost 16.6% that year, this lost 9.5%, because it held commodities and cash instead of bonds.
- **Almost nothing fitted to the data.** Only the number of hedges was chosen on training, and all four choices scored about the same.
- **Stays invested.** 60% is always in stocks, so it doesn't miss rebounds like the trend strategies do.
- **Easy to explain.** It's a 60/40 with one extra rule for the 40%.

## Limitations

- **It doesn't make crashes smaller.** In 2008 and COVID it lost about the same as a 60/40. The 60% in stocks is the problem: no hedge choice can make up for a big loss on 60% of the money.
- **The hedge follows the past, so it can pick the wrong one.** Before the 2011 euro crisis, commodities and gold had been going up, so it held 37% in them. Commodities then fell while Treasuries rose, and it lost twice as much as a 60/40.
- **The test was helped by gold.** It held 15% gold on average in 2019-2026, and gold had a very strong run.
- **Lost in training.** When bonds are a good hedge, switching away from them only costs money.

## Reflection

I built this because the hedge analysis showed bonds aren't always a hedge, and I wanted to fix the 60/40. It partly worked: it beat the 60/40 in the test, and it did best exactly when bonds failed (2022).

But the bigger lesson was the opposite of what I expected. I thought picking the right hedge would make crashes much smaller. It didn't. **How much you lose in a crash depends mostly on how much stock you still hold, not on which hedge you hold next to it.** That's why dual momentum, which can drop stocks completely, gained 2% in the 2008 crash while this lost 29%. That's what I tried next: [strategy 6](../vol_scaled_60_40/) holds less stock when the market gets jumpy.

## Files

```
strategies/hedged_60_40/hedge.py         the weights: 60% stocks + the top 2 hedges (momentum or correlation)
strategies/hedged_60_40/train_search.py  how many hedges (training)
strategies/hedged_60_40/run_periods.py   selloffs, holdings, chart
reports/strategy_summary.py              training vs test, yearly returns, key events
reports/plot_results.py                  the charts on this page
```

Run from the project folder:

```bash
python3 strategies/hedged_60_40/train_search.py
python3 strategies/hedged_60_40/run_periods.py
python3 reports/strategy_summary.py
python3 reports/plot_results.py
```

<!-- checks:start -->
## Is it luck? (proof checks)

Sharpe ratios. Each data set keeps one asset list for every period. Confidence = share of 5000 made-up histories where this strategy beat the market. [How the checks work, and the data behind them](../../checks/README.md).

| Data set | Older years | Training | Test | Confidence, test | Confidence, whole data set |
|---|---|---|---|---|---|
| Real ETFs (2008-2026) | | 0.51 | 0.98 | 90% | 89% |
| Stand-in funds (1992-2026) | 0.65 | 0.48 | 0.99 | 94% | 99% |
| 99 years (1927-2026) | 0.47 | 0.68 | 1.04 | 96% | 100% |
| *The market, same periods* | 0.43 / 0.40 | 0.47 / 0.46 / 0.57 | 0.79 / 0.77 / 0.85 | | |

This strategy beat the market in 4 of 5 20-year blocks since 1927. Market rows list stand-ins / 99 years for older years and ETFs / stand-ins / 99 years for training and test.
<!-- checks:end -->
