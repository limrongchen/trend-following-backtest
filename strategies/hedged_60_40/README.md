# Strategy 5: 60/40 with a Momentum Hedge

60% in US stocks all the time, like a normal 60/40. But the other 40% isn't always bonds: every month it goes to the 2 hedges that are working right now, out of long Treasuries, mid Treasuries, gold and commodities. If a hedge can't beat cash, that part sits in cash.

**Headline result:** it lost to a plain 60/40 in training (Sharpe 0.51 vs 0.65, 2008-2018) but beat it in the test (0.98 vs 0.71, 2019-2026) and on older data (0.61 vs 0.52, 1992-2008). Its best moment was 2022, when bonds fell with stocks: -13.1% vs -20.7%.

## Big picture: vs S&P 500 and 60/40

![Strategy 5 in three periods](../../reports/hedged_60_40/periods.png)

| Sharpe | 1992-2008 | 2008-2018 | 2019-2026 |
|---|---|---|---|
| **5. 60% stocks + momentum hedge** | **0.61** | 0.51 | **0.98** |
| 60/40 (fixed bonds) | 0.52 | **0.65** | 0.71 |
| S&P 500 | 0.43 | 0.47 | 0.79 |

The 1992-2008 period uses index funds as stand-ins for the ETFs and has no gold (no data that far back). It's the same data I used to check strategy 1, and I had never looked at it before that.

## Vs my other strategies

| 2019-2026 | Sharpe | CAGR | Max drawdown |
|---|---|---|---|
| 1. Dual momentum | **1.07** | 14.9% | **-12.8%** |
| **5. 60% stocks + momentum hedge** | 0.98 | **15.2%** | -19.6% |
| 2. MA filter | 0.85 | 8.8% | -7.1% |
| 3. Sector rotation | 0.68 | 8.9% | -10.7% |

It's a different kind of strategy from 1, 2 and 3. Those can leave the stock market completely. This one always keeps 60% in stocks, so it's for someone who wants to stay invested and only make the bond part smarter.

## How it works

At the end of every month:

1. **Stocks:** 60% in SPY. This never changes.
2. **Score each hedge.** Average of its 3, 6 and 12-month returns, the same score as strategy 1. The hedges are TLT, IEF, GLD and DBC.
3. **Pick the top 2**, 20% each.
4. **Check against cash.** If a pick scores lower than BIL, its 20% goes to BIL.
5. **Trade on the next day**, the first trading day of the next month.

Example: in 2022 bonds were falling, so neither TLT nor IEF was in the top 2. During that selloff (January to October) it held on average 18% commodities, 8% gold and 14% cash, and no bonds at all.

## How I chose the settings, and why

The idea came from my [hedge analysis](../../README.md#cross-asset-hedges-when-do-bonds-protect-stocks): since 1986, stocks and long Treasuries only moved in opposite directions from about 2000 to 2021. A 60/40 assumes bonds are always the hedge. I wanted a 60/40 that checks which hedge is working instead.

Like my other strategies, I split the data. **Training (Jun 2008 to Dec 2018)** is for choosing settings, **test (Jan 2019 to Dec 2026)** is run once. The 1992-2008 stand-in data is an extra check.

**What I fixed in advance, and why:**

| Choice | Why |
|---|---|
| **60% stocks, 40% hedge** | Same split as a normal 60/40. That way the only difference from the benchmark is how the hedge is chosen, so any gap comes from that. |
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

All four are within 0.05 of each other, which is way inside the noise, so I took the middle: **top 2** (20% each). Holding more only made the drawdown a little smaller.

The important thing in this table: **every setting lost to the plain 60/40 in training.** 2008 to 2018 had falling rates, so bonds were the best hedge almost the whole time, and switching away from them only cost money. With my other strategies, losing to the benchmark in training would have stopped me from running the test. Here I had already seen the test results before adding this training step (my first version fixed top 2 without testing 1, 3 or 4), so I'm keeping it, but as a trade-off, not as a better 60/40.

**What I also tried: picking hedges by correlation (H2).** "Which hedge is working" could also mean "which one doesn't move with stocks". So I locked a second version at the same time: hold the 2 hedges with the lowest correlation to SPY over the last 3 months. It made almost no difference (Sharpe 0.49, 0.69, 0.73 vs 60/40's 0.52, 0.65, 0.71), because for most of the last 20 years the asset least correlated with stocks was bonds. So it mostly just held bonds.

To be honest: both versions were fixed before running, but choosing H1 over H2 and making it a strategy happened after I saw all three periods.

## Training vs test

| | Extra check 1992-2008 | Training 2008-2018 | Test 2019-2026 |
|---|---|---|---|
| Sharpe, strategy 5 | **0.61** | 0.51 | **0.98** |
| Sharpe, 60/40 | 0.52 | **0.65** | 0.71 |
| CAGR, strategy 5 | **10.0%** | 5.9% | **15.2%** |
| CAGR, 60/40 | 8.8% | **7.0%** | 10.7% |
| Max drawdown, strategy 5 | -28.8% | -34.2% | **-19.6%** |
| Max drawdown, 60/40 | **-24.0%** | **-30.4%** | -21.2% |

So it lost in training and won in both other periods. That fits the hedge analysis: it loses to 60/40 when bonds are a good hedge (falling rates, 2008-2018), and wins when they aren't (rising rates in the 1990s, inflation in 2022).

## Full results

**Big selloffs**

| Selloff | Strategy 5 | 60/40 | Dual momentum | S&P 500 |
|---|---|---|---|---|
| 1998 LTCM | -9.1% | -9.4% | **-8.0%** | -18.8% |
| 2000-02 dot-com | -24.4% | -21.6% | **-1.9%** | -47.4% |
| 2008 crash | -29.2% | -27.7% | **+2.0%** | -46.4% |
| 2011 euro crisis | -14.1% | -6.6% | **-4.8%** | -18.6% |
| 2020 COVID | -19.1% | -18.7% | **-6.4%** | -33.7% |
| 2022 inflation | -13.1% | -20.7% | **-9.2%** | -24.5% |
| 2025 April | -12.7% | -10.6% | **-9.0%** | -18.8% |

**What it held during each selloff (%)**

| Selloff | Stocks | Long Treasuries | Mid Treasuries | Gold | Commodities | Cash |
|---|---|---|---|---|---|---|
| 2000-02 dot-com | 60 | 14 | 11 | | 11 | 3 |
| 2008 crash | 60 | 18 | 10 | 8 | 5 | 0 |
| 2011 euro crisis | 60 | 3 | 0 | 20 | 17 | 0 |
| 2020 COVID | 60 | 20 | 0 | 20 | 0 | 0 |
| 2022 inflation | 60 | 0 | 0 | 8 | 18 | 14 |

Source: `reports/hedged_60_40/results.md`.

## Strengths

- **It handles inflation selloffs.** In 2022 bonds and stocks fell together. A 60/40 lost 20.7%, this lost 13.1% because it held commodities and cash instead of bonds.
- **Almost nothing fitted to the data.** Only the number of hedges was chosen on training, and all four choices scored about the same.
- **Easy to explain.** It's a 60/40 with one extra rule for the 40%.

## Limitations

- **It doesn't make crashes smaller.** In 2000-02, 2008 and 2020 it lost about the same as a 60/40. The 60% in stocks is the problem: no hedge choice can make up for a big stock loss on 60% of the money. Strategy 1 does much better in crashes because it can sell stocks too.
- **The hedge follows the past, so it can pick the wrong one.** Before the 2011 euro crisis, commodities and gold had been going up, so it held 37% in them. Commodities then fell 19.7% while Treasuries rose 34.6%, and it lost twice as much as a 60/40.
- **2019-2026 was helped by gold.** It held 15% gold on average in that period, and gold had a very strong run. Without that, the gap to 60/40 would be smaller.
- **Lost in 2008-2018.** Falling rates made bonds the best hedge almost the whole time, and switching away from them only cost money.

## Reflection

I built this because the hedge analysis showed bonds aren't always a hedge, and I wanted to fix the 60/40. It partly worked: it beat the 60/40 in two of three periods, and it did best exactly when bonds failed (2022).

But the bigger lesson was the opposite of what I expected. I thought picking the right hedge would make crashes much smaller. It didn't. **How much you lose in a crash depends mostly on how much stock you still hold, not on which hedge you hold next to it.** That's why strategy 1, which can drop stocks completely, lost 1.9% in the dot-com crash while this one lost 24.4%. Real hedge funds that don't lose in crashes get there by shorting or by cutting stock exposure, not just by owning a better hedge. That's what I tried next: [strategy 6](../vol_scaled_60_40/) cuts the stock part when the market gets jumpy.

## Files

```
strategies/hedged_60_40/hedge.py         the weights: 60% stocks + the top 2 hedges (momentum or correlation)
strategies/hedged_60_40/train_search.py  how many hedges (training)
strategies/hedged_60_40/run_periods.py   all three periods, selloffs, holdings, chart
```

Run from the project folder (needs `python3 data/download_long.py` for 1992-2008):

```bash
python3 strategies/hedged_60_40/train_search.py
python3 strategies/hedged_60_40/run_periods.py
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
