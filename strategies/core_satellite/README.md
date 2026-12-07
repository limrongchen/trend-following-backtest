# Strategy 5: Core + Satellite

My momentum strategies are slow to come back after a crash. In the 2009 rebound, dual momentum made 11% while the S&P 500 made 67%. This strategy keeps part of the money in a 60/40 "core" that never leaves the market, so it catches the rebound.

I tested it on two of my strategies separately:

| | Core share | Test Sharpe | 2009 rebound | Passed? |
|---|---|---|---|---|
| **A. Dual momentum + core** | 50% | 0.90 (was 0.96) | 23% (was 11%) | no |
| **B. Sector rotation + core** | 25% | 0.70 (was 0.67) | 18% (was 12%) | yes, by a small margin |

**Headline result:** the core really does catch more of every rebound, but it also loses more in every crash. It's a trade-off, not a free improvement.

## The problem it tries to fix

After a crash, momentum still holds whatever went up **during** the crash (Treasuries, gold). Those are exactly the things that do worst in the rebound:

| 2009 rebound (Mar to Dec) | Return |
|---|---|
| EFA (stocks outside the US) | +79.7% |
| QQQ | +78.7% |
| SPY | +67.4% |
| GLD | +18.5% |
| TLT | -10.5% |

Momentum only sees the new trend after 3 to 12 months, so it comes back late.

## How it works

Split the money in two:

- **Core:** a fixed 60% SPY / 40% IEF. It never leaves the market, so it always catches the rebound.
- **Satellite:** the momentum strategy. It protects in long crashes.

Rebalance back to the chosen split every month.

The two are weak at different times. 60/40 is bad in a long crash (2008: -28%) but good in a rebound (2009: +35%). Momentum is the opposite.

**How I tested both versions (rules written before running):**
1. On training only (2008-2018), try 0%, 25%, 50%, 75%, 100% in the core.
2. Pick the best training Sharpe among 25/50/75%.
3. Run the test (2019-2026) once.
4. **Passed** = higher Sharpe than the original in both training and test, or a smaller drawdown in both without a lower Sharpe.

---

## A. Dual momentum + core

### Big picture

![Dual momentum + core vs benchmarks](../../reports/core_satellite/dm_core_vs_benchmarks.png)

| Test 2019-2026 | Sharpe | CAGR | Max drawdown |
|---|---|---|---|
| Dual momentum + 50% core | 0.90 | 12.0% | -15.8% |
| Dual momentum (original) | **0.96** | 13.7% | **-12.8%** |
| S&P 500 (SPY) | 0.74 | **16.1%** | -33.7% |
| 60/40 | 0.67 | 10.1% | -21.2% |

### How I chose the core share

![Dual momentum: core share search](../../reports/core_satellite/train_search_dm.png)

| Core share | 0% | 25% | **50%** | 75% | 100% |
|---|---|---|---|---|---|
| Training Sharpe | 0.64 | 0.72 | **0.75** | 0.72 | 0.64 |
| 2009 rebound | 11.2% | 17.0% | 22.9% | 29.0% | 35.3% |

The Sharpe line is a hill: too little core doesn't help, too much and the crash protection is gone. 50% is the top. The rebound line goes straight up: more core always catches more rebound.

### Training vs test

![Dual momentum: original vs core](../../reports/core_satellite/vs_original_dm.png)

| | Training Sharpe | Test Sharpe | Test max drawdown |
|---|---|---|---|
| Dual momentum | 0.64 | **0.96** | **-12.8%** |
| + 50% core | **0.75** | 0.90 | -15.8% |

It won in training and lost in the test. **Did not pass.**

### Key events

| Event | Dual momentum | + 50% core | SPY |
|---|---|---|---|
| 2008 crash | **+2.0%** | -13.7% | -46.4% |
| 2009 rebound | 11.2% | **22.9%** | 67.4% |
| COVID crash | **-6.4%** | -12.5% | -33.7% |
| COVID rebound | 19.0% | **25.1%** | 57.4% |
| 2022 inflation year | **-9.5%** | -13.0% | -18.2% |
| 2023 rally | 11.3% | **14.0%** | 26.2% |

The 2009 rebound doubled, but the 2008 crash went from +2% to -14%. Dual momentum is already my best strategy, and half of it was swapped for plain 60/40, so it gave up more than it gained.

---

## B. Sector rotation + core

### Big picture

![Sector rotation + core vs benchmarks](../../reports/core_satellite/sector_core_vs_benchmarks.png)

| Test 2019-2026 | Sharpe | CAGR | Max drawdown |
|---|---|---|---|
| Sector rotation + 25% core | **0.70** | 9.1% | -12.1% |
| Sector rotation (original) | 0.67 | 8.7% | **-10.7%** |
| S&P 500 (SPY) | **0.74** | **16.1%** | -33.7% |
| 60/40 | 0.67 | 10.1% | -21.2% |

### How I chose the core share

![Sector rotation: core share search](../../reports/core_satellite/train_search_sector.png)

| Core share | 0% | **25%** | 50% | 75% | 100% |
|---|---|---|---|---|---|
| Training Sharpe | 0.69 | **0.74** | 0.74 | 0.70 | 0.64 |
| 2009 rebound | 12.1% | 17.6% | 23.4% | 29.2% | 35.3% |

25% and 50% tied at 0.74, so the rule took the first one, 25%. Less core here, because sector rotation already holds a lot of stocks.

### Training vs test

![Sector rotation: original vs core](../../reports/core_satellite/vs_original_sector.png)

| | Training Sharpe | Test Sharpe | Test max drawdown |
|---|---|---|---|
| Sector rotation | 0.69 | 0.67 | **-10.7%** |
| + 25% core | **0.74** | **0.70** | -12.1% |

Higher Sharpe in both periods. **Passed.** But the gaps (0.05 and 0.03) are much smaller than the noise in a Sharpe ratio (about 0.3), so I'd call it "same direction both times", not "proven better".

### Key events

| Event | Sector rotation | + 25% core | SPY |
|---|---|---|---|
| 2008 crash | **+0.6%** | -7.0% | -46.4% |
| 2009 rebound | 12.1% | **17.6%** | 67.4% |
| COVID crash | **-9.5%** | -11.7% | -33.7% |
| COVID rebound | 13.4% | **17.7%** | 57.4% |
| 2022 inflation year | **-7.1%** | -9.4% | -18.2% |
| 2023 rally | 2.9% | **6.3%** | 26.2% |

Same pattern, but smaller: a small core means a small extra crash loss, and sector rotation needed the rebound help more (it only made 2.9% in 2023).

---

## A vs B

![Core + satellite vs earlier strategies](../../reports/core_satellite/cs_vs_earlier.png)

| | A. Dual momentum + core | B. Sector rotation + core |
|---|---|---|
| Core share chosen | 50% | 25% |
| Test Sharpe vs original | 0.90 vs **0.96** | **0.70** vs 0.67 |
| 2009 rebound vs original | **+11.7 points** | +5.5 points |
| 2008 crash vs original | -15.7 points | **-7.6 points** |
| Passed? | no | yes |

The core helped the weaker strategy (sector rotation) and hurt the stronger one (dual momentum). Dual momentum already handled 2008 and 2020 well, so swapping half of it for 60/40 mostly added crash losses. Sector rotation was weak in rallies, so a small core filled a real gap.

## Can the core be "smart"?

The obvious next idea: only hold the core when the market isn't falling. I tested a "smart core" that holds 60/40 only when SPY's last 2 months beat cash, and sits in cash otherwise. It failed in training for both strategies, so I never ran it on the test (`smart_core_check.py`).

![Why the core can't be smart](../../reports/core_satellite/smart_core.png)

| Training | Sharpe | 2008 crash | 2009 rebound |
|---|---|---|---|
| Dual momentum + core | **0.75** | -13.7% | **22.9%** |
| Dual momentum + smart core | 0.68 | **-1.8%** | 13.4% |
| Sector rotation + core | **0.74** | -7.0% | **17.6%** |
| Sector rotation + smart core | 0.70 | **-0.9%** | 13.0% |

It avoided the crash, but it also lost almost all the rebound gain. The chart shows why. On 9 March 2009, the exact bottom, SPY's last 2 months were **-24%**, so the signal said "crash". It only turned back on in May, after SPY had already gone up **30%** from the bottom.

At the start of a rebound, every signal that looks backwards still says "crash". So the same signal can't avoid the crash and catch the start of the rebound.

I also tried volatility targeting (cut exposure when the strategy's own volatility gets high). It barely changed anything, because momentum already gets out before volatility spikes, so I dropped it.

## Strengths

- **It really does fix the slow rebound.** Every rebound got better in both versions.
- **Simple.** One fixed split, rebalanced monthly.
- **You can choose your own trade-off.** The search charts show exactly how much rebound you gain and how much crash you take for each core size.

## Limitations

- **It's a trade-off, not an improvement.** More rebound always comes with more crash loss.
- **The Sharpe gains are small**, within the noise of one backtest.
- **It hurt my best strategy.** Dual momentum + core did worse than dual momentum alone in the test.

## Reflection

I spent a lot of time trying to make momentum catch rebounds: faster signals, canaries, shorting, and a smart core. They all failed for the same reason. At the bottom of a crash, the recent past looks terrible, so any rule built on past prices says "stay out" right when the rebound starts.

The core works because it doesn't try to be clever. It just never leaves. That's why it catches the rebound, and also why it takes the crash.

Testing it on two strategies taught me something extra: **the same fix doesn't help every strategy.** It helped sector rotation, which was weak in rallies, and hurt dual momentum, which was already balanced. A fix should go where the weakness actually is.

What I learned overall: **some problems can't be solved, only traded off.** The useful thing is to measure the trade-off clearly and pick a point on it.

## Files

```
strategies/bases.py                            the two base strategies and shared helpers
strategies/core_satellite/core_satellite.py    core + satellite weights (and the smart core)
strategies/core_satellite/train_search.py      choose the core share (training)
strategies/core_satellite/run_test.py          test period, run once
strategies/core_satellite/smart_core_check.py  why a "smart" core doesn't work (training)
```

Run from the project folder:

```bash
python3 strategies/core_satellite/train_search.py
python3 strategies/core_satellite/run_test.py
python3 strategies/core_satellite/smart_core_check.py
```
