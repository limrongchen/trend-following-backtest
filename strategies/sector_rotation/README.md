# Strategy 3: Sector Rotation

Every month I rank the 9 US sector ETFs, plus Treasuries and gold, by their trend. I hold the top 10. Anything weaker than cash goes to cash.

I built this in two steps. **v1** used only the 9 sectors and lost to the S&P 500. **v2** (final) added bonds and gold.

**Headline result:** adding bonds and gold **cut the worst drop in half**, from -20.5% to -10.7% on the test period, and v2 never had to sit 100% in cash. But it still reacts slowly and misses big rallies.

## Big picture: vs S&P 500 and 60/40

![Sector rotation vs benchmarks](../../reports/sector_rotation/final_vs_benchmarks.png)

| Test 2019-2026 | Sharpe | CAGR | Max drawdown |
|---|---|---|---|
| **Sector rotation v2** | 0.68* | 8.9% | **-10.7%** |
| S&P 500 (SPY) | **0.79** | **17.2%** | -33.7% |
| 60/40 | 0.71 | 10.7% | -21.2% |

\* v2 was built after I saw v1's test result, so its test is not fully out-of-sample (see below).

Its Sharpe is a bit lower than the S&P 500's, about the same as 60/40. Its real advantage is the drawdown, about a third of the S&P 500's.

## Vs my other strategies

![Sector rotation vs earlier strategies](../../reports/sector_rotation/final_vs_earlier.png)

| Test 2019-2026 | Sharpe | CAGR | Max drawdown |
|---|---|---|---|
| 1. Dual momentum | **1.07** | **14.9%** | -12.8% |
| 2. MA filter | 0.85 | 8.8% | **-7.1%** |
| **3. Sector rotation v2** | 0.68 | 8.9% | -10.7% |

It didn't beat either of the first two. Dual momentum still has the best Sharpe, the MA filter still has the smallest drop.

One thing surprised me: in training, v2 actually beat dual momentum (Sharpe 0.69 vs 0.64). In the test it lost by a lot (0.68 vs 1.07). With a standard error of about 0.34, that 0.05 lead in training was just noise. That's why I don't trust a ranking from one backtest.

## How it works

The final pool (v2): the 9 SPDR sectors (XLK tech, XLF financials, XLE energy, XLV health care, XLY consumer discretionary, XLP consumer staples, XLI industrials, XLU utilities, XLB materials), plus TLT, IEF, GLD, and cash (BIL).

Same rules as dual momentum:

1. **Score** each ETF: the average of its 3, 6 and 12-month returns.
2. **Pick the top 10**, each with a 1/10 seat.
3. **Check against cash:** if a pick scores lower than BIL, its seat goes to BIL.
4. **Trade** on the first trading day of the next month.

## Step 1: v1, sectors only

**Why I tried it.** I wanted to know: is it better to rotate between *sectors* inside the stock market, instead of between *asset classes* like dual momentum? My guess was yes, because some sectors grew really fast in these years (tech, energy in 2022).

**Choosing N (training only).** Pool: 9 sectors + BIL.

| Top N | Sharpe | CAGR | Max drawdown |
|---|---|---|---|
| 1 | 0.20 | 2.3% | -40.0% |
| 2 | 0.41 | 5.8% | -31.2% |
| 3 | 0.45 | 6.0% | -25.1% |
| **4** | **0.50** | 6.7% | -21.0% |
| 5 | 0.48 | 6.2% | -18.5% |

Top 3 to 5 is a stable group, so I locked top 4, the middle. I reused the 3 + 6 + 12 blend from strategy 1 and didn't search it again, to keep the number of tests small.

**v1 test result: it lost.**

| Test 2019-2026 | Sharpe | CAGR | Max drawdown |
|---|---|---|---|
| v1 sectors | 0.60 | 11.2% | -20.5% |
| S&P 500 | 0.79 | 17.2% | -33.7% |

My guess was wrong. It had the lowest Sharpe of everything I'd tested.

### Why v1 failed

I looked at what it held and when (`why_it_failed.py`).

**1. It could only hide in cash.** In a real crash, all 9 sectors fall together. In 2008 to 2009 it sat 100% in cash for 7 months. Cash paid almost nothing, so the value just stayed flat at -15% while it waited.

**2. It reacted too slowly.** In 2023, tech (XLK) went up 56%, but v1 only bought it in April. It held energy (XLE) for 7 months of 2023, because energy's 2022 numbers still looked good, even though XLE returned -0.6% that year. Momentum looks at the past, so when the trend flips, it's always a step behind.

| 2023 | Return |
|---|---|
| XLK tech | **+56.0%** |
| XLY consumer discretionary | +39.6% |
| XLE energy (held 7 months) | **-0.6%** |
| XLP consumer staples | -0.8% |

**3. But it did find the right sector in 2022.** From April 2022 it held energy every month and finished the year at +1.0%, while SPY lost 18%. So catching a strong sector works. It just can't protect you from a fall that hits every sector.

## Step 2: how I improved it

The main problem was having nowhere good to hide. So I gave it somewhere: **long Treasuries (TLT), medium Treasuries (IEF) and gold (GLD)**. These often go up when stocks fall (but not always, see 2022 below).

**Choosing N again (training only).** Pool: 9 sectors + TLT, IEF, GLD + BIL.

| Top N | Sharpe | Max drawdown |
|---|---|---|
| 1 | 0.10 | -33.6% |
| 4 | 0.47 | -17.9% |
| 6 | 0.60 | -15.8% |
| 8 | 0.70 | -13.9% |
| 9 | 0.70 | -12.7% |
| **10** | **0.69** | -12.3% |
| 11 | 0.70 | -11.1% |
| 12 | 0.71 | -10.2% |

Top 8 to 12 are all 0.69 to 0.71. How do I know if 0.71 is really better than 0.69? A Sharpe over 10.6 years has a standard error of about **0.34** (Lo, 2002). A 0.02 difference is nothing compared to that. So I didn't take the top one. I took **top 10**, the middle of the stable group. The code picks it with this rule, I don't pick it by hand.

**Which rule actually cuts the risk?** I ran two control groups on training:

| | Sharpe | Max drawdown |
|---|---|---|
| All 12 assets, equal weight, never go to cash | 0.57 | **-38.8%** |
| Top 12 with the cash check | 0.71 | **-10.2%** |

Same 12 assets, same diversification. The only difference is "if it's weaker than cash, go to cash". That one rule took the drawdown from -39% to -10%. Picking the top 8 vs top 12 made almost no difference. **So the protection comes from getting out of losers (absolute momentum), not from picking winners (relative momentum).**

You can see it in 2008 (`filter_check.py`). The sectors drop out one by one until only Treasuries and cash are left:

| Month | Held |
|---|---|
| Jul 2008 | XLE, XLU, XLB, TLT, IEF, GLD (8% each), cash 50% |
| Oct 2008 | XLP, TLT, IEF (8% each), cash 75% |
| Dec 2008 | TLT, IEF (8% each), cash 83% |

## v1 vs v2

![v1 vs v2](../../reports/sector_rotation/v2_vs_v1.png)

| | v1 sectors only | v2 + bonds and gold |
|---|---|---|
| Training Sharpe | 0.50 | **0.69** |
| Test Sharpe | 0.60 | **0.68** |
| Test CAGR | **11.2%** | 8.9% |
| Test max drawdown | -20.5% | **-10.7%** |
| Volatility (full period) | 14.8% | **9.5%** |
| Months 100% in cash | 8 | **0** |
| COVID crash | -20.5% | **-9.5%** |
| 2022 inflation year | **+1.0%** | -7.1% |

**Where the money sat:**

![Allocation over time](../../reports/sector_rotation/v2_allocation.png)

| Average weight | v1 | v2 | v1 in 2008 crash | v2 in 2008 crash |
|---|---|---|---|---|
| Stocks | 92% | 67% | 7% | 3% |
| Bonds | 0% | 9% | 0% | **20%** |
| Gold | 0% | 6% | 0% | 3% |
| Cash | 8% | 18% | **93%** | 74% |

v2 is better in 3 ways. It falls half as much, it moves half as much day to day, and in 2008 it hid in bonds that were going up instead of sitting in cash.

But v2 lost to v1 in **2022**. That was an inflation shock, so stocks and bonds fell together and bonds couldn't help. v1 only held 4 sectors, and one was energy, so it won big. v2 holds 10, so the energy gain was spread thin. Spreading out protects you in normal crashes, but you give up the upside of a concentrated bet.

## Training vs test (v2)

| | Training 2008-2018 | Test 2019-2026 |
|---|---|---|
| Sharpe | 0.69 | 0.68 |
| CAGR | 6.8% | 8.9% |
| Max drawdown | -12.3% | -10.7% |

v2 was very steady between the two periods. Sharpe and drawdown barely moved, which is a good sign that the settings weren't just fitted to the training data.

## Full results

Numbers include 0.1% cost on every trade. Sharpe is measured on returns above cash. Sources: `reports/sector_rotation/summary.md`, `reports/sector_rotation/v2_report.md`.

**Test period, yearly returns**

| Year | v2 | v1 | SPY | 60/40 |
|---|---|---|---|---|
| 2019 | 13.4% | 24.3% | 31.1% | 21.7% |
| 2020 | 10.9% | 12.9% | 18.3% | 16.7% |
| 2021 | 22.5% | 17.4% | 28.7% | 15.1% |
| 2022 | -7.1% | **+1.0%** | -18.2% | -16.6% |
| 2023 | 2.9% | 0.4% | 26.2% | 16.8% |
| 2024 | 11.9% | 14.0% | 24.9% | 14.2% |
| 2025 | 10.3% | 3.3% | 17.7% | 13.9% |
| 2026 (to Sep) | 6.0% | 15.1% | 12.7% | 5.6% |

**Key events**

![Crisis returns](../../reports/sector_rotation/v2_crisis_returns.png)

| Event | v2 | v1 | SPY | 60/40 |
|---|---|---|---|---|
| 2008 crash (Sep 08 to Mar 09) | **+0.6%** | -4.1% | -46.4% | -27.7% |
| 2009 rebound (Mar to Dec 09) | 12.1% | 12.3% | **67.4%** | 35.3% |
| 2015-16 choppy market | -7.8% | -10.1% | -13.0% | **-5.4%** |
| COVID crash (Feb to Mar 20) | **-9.5%** | -20.5% | -33.7% | -18.7% |
| 2022 inflation year | -7.1% | **+1.0%** | -18.2% | -16.6% |
| 2023 AI rally | 2.9% | 0.4% | **26.2%** | 16.8% |

## Strengths

- **Small drops.** -10.7% on the test vs -33.7% for SPY.
- **Never stuck in cash.** It always had bonds or gold to move into.
- **It catches strong sectors.** Energy in 2022 is a good example.
- **It showed me where risk control comes from.** The control groups proved the cash check does most of the work.

## Limitations

- **Slow to react, misses rallies.** In the 2009 rebound it made 12% while SPY made 67%. In the 2023 AI rally, 3% vs 26%. Adding bonds fixed the crash problem, but not this one.
- **Bonds don't help in an inflation shock.** In 2022 stocks and bonds fell together.
- **The v2 test is not clean.** I saw the test period through v1 before building v2.
- **Short history.** About 10 years of training and 8 of test. A Sharpe gap under about 0.3 can just be noise.

## Reflection

I started this one sure it would win. Sectors like tech and energy had huge runs, so rotating into the hot sector should beat rotating between broad asset classes. It didn't. The 9 sectors are all still stocks. When the whole market falls, they fall together, and there's nowhere to go but cash.

Fixing that taught me the most important thing in this whole project: **the risk control doesn't come from picking the best assets. It comes from getting out of the bad ones.** Top 8 and top 12 had the same Sharpe. But taking away the cash check made the drawdown jump from -10% to -39%. Same assets, same diversification, one rule.

I also learned to be careful with my own improvements. v2 looks better, but I built it after seeing v1's test, so its test isn't clean. I wrote that down instead of hiding it.

The problem I couldn't fix is speed. Every momentum strategy I've tested came back too late after crashes (2009, 2023). That's why the next strategy, DAA, uses "canary" assets that are supposed to warn earlier.

## Files

```
strategies/sector_rotation/common.py                         load data, build pools, print holdings, Sharpe error
strategies/sector_rotation/v1_sectors_only/train_search.py   v1 search, top 1 to 5 (training)
strategies/sector_rotation/v1_sectors_only/run_test.py       v1 test, run once
strategies/sector_rotation/v1_sectors_only/why_it_failed.py  yearly returns, 2022 and 2023 holdings
strategies/sector_rotation/v2_sectors_hedge/train_search.py  v2 search, top 1 to 12, controls, picks N
strategies/sector_rotation/v2_sectors_hedge/filter_check.py  which rule cuts the risk
strategies/sector_rotation/v2_sectors_hedge/run_test.py      v2 test
strategies/sector_rotation/v2_sectors_hedge/compare_report.py v1 vs v2 tables and charts
reports/strategy_summary.py                                  training vs test, yearly returns, key events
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
python3 reports/strategy_summary.py
```

<!-- checks:start -->
## Is it luck? (proof checks)

Sharpe ratios. Each data set keeps one asset list for every period. Confidence = share of 5000 made-up histories where this strategy beat the market. [How the checks work, and the data behind them](../../checks/README.md).

| Data set | Older years | Training | Test | Confidence, test | Confidence, whole data set |
|---|---|---|---|---|---|
| Real ETFs (2008-2026) | | 0.69 | 0.68 | 30% | 68% |
| Stand-in funds (1992-2026) | 0.73 | 0.76 | 0.75 | 52% | 98% |
| 99 years (1927-2026) | 0.66 | 0.97 | 0.75 | 39% | 100% |
| *The market, same periods* | 0.43 / 0.40 | 0.47 / 0.46 / 0.57 | 0.79 / 0.77 / 0.85 | | |

This strategy beat the market in 5 of 5 20-year blocks since 1927. Market rows list stand-ins / 99 years for older years and ETFs / stand-ins / 99 years for training and test.
<!-- checks:end -->
