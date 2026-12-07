# Strategy 1: Dual Momentum

Every month I hold the 4 ETFs with the strongest recent trend. If one of them is doing worse than cash, I hold cash instead.

**Headline result:** on the test period (2019 to 2026) it had a Sharpe of **0.96** vs 0.74 for the S&P 500, and its worst drop was **-12.8%** vs -33.7%.

## Big picture: vs S&P 500 and 60/40

![Dual momentum vs benchmarks](../../reports/dual_momentum/dm_vs_benchmarks.png)

| Test 2019-2026 | Sharpe | CAGR | Max drawdown |
|---|---|---|---|
| **Dual momentum** | **0.96** | 13.7% | **-12.8%** |
| S&P 500 (SPY) | 0.74 | **16.1%** | -33.7% |
| 60/40 | 0.67 | 10.1% | -21.2% |

So it makes less money than just buying the S&P 500, but it falls a lot less. I see it as a safer plan, not a plan to beat the market on return.

## Vs my other strategies

![All strategies](../../reports/comparison/all_strategies.png)

| Test 2019-2026 | Sharpe | CAGR | Max drawdown |
|---|---|---|---|
| **1. Dual momentum** | **0.96** | **13.7%** | -12.8% |
| 2. MA filter | 0.76 | 8.1% | **-7.1%** |
| 3. Sector rotation | 0.67 | 8.7% | -10.7% |

Out of the three, this one gives the best return for the risk.

## How it works

The pool is 8 ETFs: US stocks (SPY), US tech (QQQ), stocks outside the US (EFA), long and medium Treasuries (TLT, IEF), gold (GLD), commodities (DBC) and cash (BIL).

At the end of every month:

1. **Score each ETF.** I take the average of its 3, 6 and 12-month returns. This is the "trend".
2. **Pick the top 4 (relative momentum).** The 4 highest scores get 25% each.
3. **Check against cash (absolute momentum).** If a pick scores lower than BIL, its 25% goes to BIL. The idea: if something can't even beat cash, why hold it?
4. **Trade on the next day.** I buy and sell on the first trading day of the next month. If I traded on the same close I used for the signal, I would be using a price I couldn't really trade at. That's look-ahead bias.

Example: say at the end of a month the top 4 are GLD, TLT, IEF and SPY, and SPY's score is below BIL's. Then I hold 25% GLD, 25% TLT, 25% IEF and 25% BIL.

## How I chose the settings, and why

I split the data in two. **Training (Jun 2008 to Dec 2018)** is for choosing settings. **Test (Jan 2019 to Dec 2026)** is kept away and run only once at the end. If I chose the settings using all the data, they would just be fitted to the past (overfitting) and the result would look better than it really is.

**Step 1: search one lookback × top N.** I tried lookbacks of 1, 3, 6, 9 and 12 months and holding the top 1 to 4. Sharpe on training (before costs):

| Lookback | Top 1 | Top 2 | Top 3 | Top 4 |
|---|---|---|---|---|
| 1 month | 0.18 | 0.35 | 0.43 | 0.36 |
| 3 months | 0.38 | 0.61 | 0.66 | 0.53 |
| 6 months | 0.28 | 0.47 | **0.73** | 0.69 |
| 9 months | -0.26 | 0.12 | 0.39 | 0.51 |
| 12 months | 0.05 | 0.20 | 0.42 | 0.54 |

What I saw:
- Holding 3 or 4 was always better than 1 or 2. Holding only 1 ETF is too concentrated, its drawdown was -35% to -65%.
- The lookback was not stable. 6 months looked best, but 9 months next to it was much worse. When the result jumps around like that, the "best" one is probably luck.

**Step 2: blend lookbacks.** So I didn't want to bet on one lookback. I averaged a few of them:

| Blend | Top 2 | Top 3 | Top 4 |
|---|---|---|---|
| 3 + 6 + 12 | 0.48 | 0.58 | **0.70** |
| 1 + 3 + 6 + 12 | 0.52 | 0.60 | 0.62 |
| 3 + 6 + 9 + 12 | 0.41 | 0.60 | 0.74 |

**Step 3: pick from the middle, not the top.** 3 + 6 + 9 + 12 was the highest (0.74), but it's only 0.04 more than 3 + 6 + 12. That gap is way smaller than the noise in a Sharpe ratio over 10 years. So I picked **3 + 6 + 12, top 4**. It sits in the middle of the good group, and it's simpler.

That was 29 tests in total. I wrote the settings into `config.py` before running the test.

## Training vs test

| | Training 2008-2018 | Test 2019-2026 |
|---|---|---|
| Sharpe | 0.64 | 0.96 |
| CAGR | 6.4% | 13.7% |
| Max drawdown | -14.1% | -12.8% |
| Sharpe vs 60/40 | about the same (0.65) | clearly better (0.67) |

The test came out **better** than training. That sounds good, but I don't fully trust it. The test period had strong trends (2020 crash and rebound, 2022 inflation, 2025 rally), which is exactly what momentum likes. In training it was only as good as 60/40 on Sharpe. Its real edge there was the drawdown (-14% vs -30%).

## Full results

Numbers include 0.1% cost on every trade. Sharpe is measured on returns above cash. Source: `reports/dual_momentum/summary.md`.

**Test period, yearly returns**

| Year | Dual momentum | SPY | 60/40 |
|---|---|---|---|
| 2019 | 12.7% | 31.1% | 21.7% |
| 2020 | 20.0% | 18.3% | 16.7% |
| 2021 | 21.6% | 28.7% | 15.1% |
| 2022 | **-9.5%** | -18.2% | -16.6% |
| 2023 | 11.3% | 26.2% | 16.8% |
| 2024 | 17.9% | 24.9% | 14.2% |
| 2025 | 24.7% | 17.7% | 13.9% |
| 2026 | 13.2% | 7.6% | 3.8% |

**Key events**

| Event | Dual momentum | SPY | 60/40 |
|---|---|---|---|
| 2008 crash (Sep 08 to Mar 09) | **+2.0%** | -46.4% | -27.7% |
| 2009 rebound (Mar to Dec 09) | 11.2% | **67.4%** | 35.3% |
| 2015-16 choppy market | -9.3% | -13.0% | **-5.4%** |
| COVID crash (Feb to Mar 20) | **-6.4%** | -33.7% | -18.7% |
| 2022 inflation year | **-9.5%** | -18.2% | -16.6% |
| 2023 AI rally | 11.3% | **26.2%** | 16.8% |

## Strengths

- **It gets out of big crashes.** In 2008 it moved to Treasuries and gold and was up 2% while SPY lost 46%.
- **It can hide in more than one place.** Bonds when growth falls (2008, 2020), commodities and cash when inflation hits (2022). That's why it beat 60/40 in 2022, when stocks and bonds fell together.
- **Simple rules.** One score, top 4, one check against cash. Easy to follow without second-guessing.

## Limitations

- **Slow to come back.** In the 2009 rebound SPY made 67%, this made 11%. The score looks back 3 to 12 months, so it only sees the new trend after a big part is gone.
- **Bad in choppy markets.** In 2015-16 trends kept flipping, so it bought after rises and sold after falls. It lost more than 60/40 there.
- **Fast crashes hit it first.** It only checks once a month, so a crash that takes a few weeks (COVID) hits it before it can move.
- **One test period.** The test was trend-friendly. I expect the future to look more like the training result.
- **Real trading costs more.** No taxes, no USD/SGD exchange rate, and I assume I trade at the close price.

## Reflection

What I learned most here is how easy it is to fool yourself with a backtest. My first search said 6 months was best, but the 9-month row next to it was terrible. If I had just picked the top number, I would have picked noise. Blending lookbacks and choosing from the middle felt worse at the time because I wasn't taking the highest score, but it's more honest.

The other thing: the strategy's real value is not return, it's avoiding the big drops. In training its Sharpe was the same as 60/40, but its worst drop was half. If I can't stomach a -30% drop and sell at the bottom, a strategy that only drops -14% is worth more to me than a slightly higher return.

Next I want to see if a simpler rule (a moving-average filter) can protect even better. That's strategy 2.

## Files

```
strategies/dual_momentum/momentum.py       past N-month return of each ETF at each month-end
strategies/dual_momentum/dual_momentum.py  blended momentum, top-N picks, cash check
strategies/dual_momentum/run_strategy.py   first version (12 months, top 3)
strategies/dual_momentum/param_search.py   search over lookback and top N (training)
strategies/dual_momentum/run_test.py       locked settings on the test period
reports/strategy_summary.py                training vs test, yearly returns, key events
```

Run from the project folder:

```bash
python3 strategies/dual_momentum/param_search.py
python3 strategies/dual_momentum/run_test.py
python3 reports/strategy_summary.py
```
