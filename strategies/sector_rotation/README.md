# Strategy 3: Sector Rotation

Each month, rank the 9 US sector ETFs plus long and medium Treasuries (TLT, IEF) and gold (GLD) by momentum. Hold the top 10, each with a 1/10 seat. Any pick weaker than cash (BIL) gives its seat to cash.

I built it in two steps. The first version (v1) used only the 9 sectors and lost to SPY. The final version (v2) added bonds and gold, which halved the drawdown.

![Sector rotation vs benchmarks](../../reports/sector_rotation/final_vs_benchmarks.png)

## Summary

**Why v2 is better than v1**

| | v1 sectors only | v2 sectors + bonds and gold |
|---|---|---|
| Where it hides in a crash | cash only | bonds, gold and cash |
| Months 100% in cash | 8 | 0 |
| COVID crash (Feb to Mar 2020) | -20.5% | -9.5% |
| Test Sharpe | 0.60 | 0.67 |
| Test max drawdown | -20.49% | -10.74% |
| Full-period volatility | 14.8% | 9.5% |

In a crash the 9 sectors fall together, so v1 can only run to cash, and cash paid almost nothing in 2008 to 2015. In 2008 and 2020 bonds went up, so v2 could hide somewhere that was still making money.

**Main weakness: it reacts slowly and misses rallies**

Momentum looks at the past 3 to 12 months, so it always moves a step behind the market.

| Event | v2 | SPY | What happened |
|---|---|---|---|
| 2009 rebound (Mar to Dec 09) | 12.1% | 67.4% | still in cash and bonds when stocks turned up |
| 2023 AI rally | 2.9% | 26.2% | held last year's winners (energy) while tech went up 56% |

Adding bonds and gold fixes the crash problem. It does not fix the slow-reaction problem. That is why the next strategy (DAA) tests canary assets that react faster.

## The pools

| v1 | XLK tech, XLF financials, XLE energy, XLV health care, XLY consumer discretionary, XLP consumer staples, XLI industrials, XLU utilities, XLB materials, BIL cash |
|---|---|
| **v2** | the 9 sectors above, plus TLT, IEF, GLD, BIL |

## Step 1, v1: sectors only

### Choosing N (training period only, Jun 2008 to Dec 2018)

| Top N | Sharpe | CAGR | Max drawdown |
|---|---|---|---|
| 1 | 0.20 | 2.32% | -39.99% |
| 2 | 0.41 | 5.75% | -31.19% |
| 3 | 0.45 | 6.01% | -25.05% |
| **4** | **0.50** | 6.67% | -20.95% |
| 5 | 0.48 | 6.15% | -18.49% |

Top 3 to 5 is a stable range, so I locked **top 4**, the middle. The momentum blend was taken from strategy 1 and not searched again, to keep the number of trials small.

### Test period (Jan 2019 to Dec 2026, run once)

| | Sharpe | CAGR | Volatility | Max drawdown |
|---|---|---|---|---|
| v1 sectors | 0.60 | 11.17% | 15.14% | -20.49% |
| Dual momentum | **0.96** | 13.70% | 11.36% | -12.78% |
| MA filter | 0.76 | 8.10% | 7.20% | **-7.06%** |
| S&P 500 (SPY) | 0.74 | **16.12%** | 19.32% | -33.72% |
| 60/40 | 0.67 | 10.15% | 11.49% | -21.18% |

v1 had the lowest Sharpe of all five. It lost to SPY.

### Why it failed

Before the test I guessed it would beat dual momentum, because some sectors grew very fast in these years. That was wrong. `why_it_failed.py` shows why:

- **It can only hide in cash.** The 9 sectors move together in a real crash. In 2008 to 2009 it sat 100% in cash for 7 months. Cash paid almost nothing then, so the drawdown stayed flat at about -15%.
- **It is late at turning points.** In 2023, tech (XLK) went up 56%, but the strategy only bought it in April. It held energy (XLE) for 7 months of 2023 because energy's 2022 momentum still looked good, even though XLE returned -0.6% that year.
- **It did find the right sector in 2022.** From April 2022 it held energy every month and ended the year at +1.0%, while SPY lost 18%. So the idea of catching strong sectors works. It just cannot protect against a fall that hits all sectors at once.

| Year | v1 sectors | Dual momentum | SPY |
|---|---|---|---|
| 2019 | 24.3% | 12.7% | 31.2% |
| 2020 | 12.9% | 20.0% | 18.3% |
| 2021 | 17.4% | 21.6% | 28.7% |
| 2022 | **1.0%** | -9.5% | -18.2% |
| 2023 | 0.4% | 11.3% | 26.2% |
| 2024 | 14.0% | 17.9% | 24.9% |
| 2025 | 3.3% | 24.7% | 17.7% |
| 2026 | 17.4% | 13.2% | 7.6% |

## v2 (final): sectors + bonds and gold

The fix: give it somewhere better to hide than cash.

![v1 vs final](../../reports/sector_rotation/v2_vs_v1.png)

### Choosing N (training period only)

| Top N | Sharpe | Max drawdown |
|---|---|---|
| 1 | 0.10 | -33.56% |
| 4 | 0.47 | -17.92% |
| 6 | 0.60 | -15.82% |
| 8 | 0.70 | -13.92% |
| 9 | 0.70 | -12.74% |
| **10** | **0.69** | -12.34% |
| 11 | 0.70 | -11.10% |
| 12 | 0.71 | -10.19% |

Top 8 to 12 are all between 0.69 and 0.71. The standard error of a Sharpe ratio over 10.6 years is about 0.34 (Lo, 2002), so a 0.02 gap is noise. I did not pick the highest number. I locked **top 10**, the middle of the stable range. The script picks it by this rule, so it is not a hand choice.

### Which rule cuts the risk?

Two control groups on the training period:

| | Sharpe | Max drawdown |
|---|---|---|
| All 12 assets, equal weight, no cash check | 0.57 | **-38.76%** |
| Top 12 with the cash check | 0.71 | **-10.19%** |

Same 12 assets, same diversification. The only difference is the rule "if weaker than cash, go to cash". That one rule cut the drawdown from -39% to -10%. Picking winners added very little: top 8 to top 12 all scored the same. `filter_check.py` shows the 2008 holdings: the stock sectors drop out one by one until only TLT, IEF and cash are left.

**Main lesson: in a diversified pool, most of the risk control comes from the cash check (absolute momentum), not from ranking (relative momentum).**

### Results

The test period had already been seen once by v1. So this is **not a clean out-of-sample test**, and I treat it as weaker evidence.

| Period | | Sharpe | CAGR | Volatility | Max drawdown |
|---|---|---|---|---|---|
| Training 2008-2018 | v1 | 0.50 | 6.7% | 14.5% | -21.0% |
| | **v2** | **0.69** | 6.8% | **9.7%** | **-12.3%** |
| Test 2019-2026 | v1 | 0.60 | 11.2% | 15.1% | -20.5% |
| | **v2** | **0.67** | 8.7% | **9.3%** | **-10.7%** |
| Full 2008-2026 | v1 | 0.54 | 8.5% | 14.8% | -21.0% |
| | **v2** | 0.68 | 7.6% | 9.5% | -12.3% |
| | Dual momentum | **0.78** | 9.5% | 10.7% | -14.1% |
| | SPY | 0.58 | 11.4% | 19.7% | -50.7% |

v2 beat v1 on Sharpe, volatility and drawdown in every period, but it still lost to dual momentum. Its Sharpe is close to SPY's, with half the volatility and a quarter of the drawdown.

### Where the money sits

![Allocation over time](../../reports/sector_rotation/v2_allocation.png)

| Average weight | v1 all months | v2 all months | v1 2008 crash | v2 2008 crash | v1 2022 | v2 2022 |
|---|---|---|---|---|---|---|
| Stocks | 92% | 67% | 7% | 3% | 83% | 53% |
| Bonds | 0% | 9% | 0% | 20% | 0% | 0% |
| Gold | 0% | 6% | 0% | 3% | 0% | 3% |
| Cash | 8% | 18% | 93% | 74% | 17% | 43% |

Months fully in cash: v1 8, v2 0.

### Crises and turning points

![Crisis returns](../../reports/sector_rotation/v2_crisis_returns.png)

| Event | v1 | v2 | Dual momentum | SPY |
|---|---|---|---|---|
| 2008 crash (Sep 08 to Mar 09) | -4.1% | 0.6% | 2.0% | -46.4% |
| 2009 rebound (Mar to Dec 09) | 12.3% | 12.1% | 11.2% | 67.4% |
| COVID crash (Feb to Mar 20) | -20.5% | -9.5% | -6.4% | -33.7% |
| 2022 inflation year | 1.0% | -7.1% | -9.5% | -18.2% |
| 2023 AI rally | 0.4% | 2.9% | 11.3% | 26.2% |

- **v2 helps in normal crashes.** In 2008 and COVID, bonds went up while stocks fell. v2 cut the COVID loss in half.
- **v2 lost to v1 in 2022.** That was an inflation shock, so stocks and bonds fell together and bonds could not help. v1 held only 4 sectors with energy as one of them. v2 holds 10, so the energy gain was diluted.
- **Every momentum strategy missed the rebounds.** In 2009 SPY made 67% and all three made about 12%. Momentum looks at the past 3 to 12 months, so it comes back in late. Adding bonds does not fix this.

## Compared with earlier strategies

![Sector rotation vs earlier strategies](../../reports/sector_rotation/final_vs_earlier.png)

Dual momentum still has the best Sharpe. The MA filter still has the smallest drawdown. Sector rotation sits between them on risk, but makes less than dual momentum.

## Limitations

- **The v2 test is not clean.** I saw the test period through v1 before building v2.
- **Short history.** About 10 years of training and 8 years of test. A Sharpe gap under about 0.3 can be noise.
- **Slow at turning points.** This is a weakness of monthly momentum in general, not only of sectors.

## Files

```
strategies/sector_rotation/common.py                     load data, build pools, print holdings, Sharpe error
strategies/sector_rotation/v1_sectors_only/train_search.py  v1 search, top 1 to 5 (training)
strategies/sector_rotation/v1_sectors_only/run_test.py      v1 test, run once
strategies/sector_rotation/v1_sectors_only/why_it_failed.py yearly returns, 2022 and 2023 holdings
strategies/sector_rotation/v2_sectors_hedge/train_search.py v2 search, top 1 to 12, controls, picks N
strategies/sector_rotation/v2_sectors_hedge/filter_check.py which rule cuts the risk
strategies/sector_rotation/v2_sectors_hedge/run_test.py     v2 test
strategies/sector_rotation/v2_sectors_hedge/compare_report.py tables and charts in this README
```

Run from the project folder:

```bash
python3 strategies/sector_rotation/v1_sectors_only/train_search.py
python3 strategies/sector_rotation/v1_sectors_only/run_test.py
python3 strategies/sector_rotation/v1_sectors_only/why_it_failed.py
python3 strategies/sector_rotation/v2_sectors_hedge/train_search.py
python3 strategies/sector_rotation/v2_sectors_hedge/filter_check.py
python3 strategies/sector_rotation/v2_sectors_hedge/run_test.py
python3 strategies/sector_rotation/v2_sectors_hedge/compare_report.py
```
