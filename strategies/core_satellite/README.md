# Strategy 4: Core + Satellite (fixing the slow rebound)

My momentum strategies come back late after a crash. In the 2009 rebound, dual momentum made 11% while the S&P 500 made 67%. This strategy keeps part of the money in a fixed stock/bond "core" that never leaves the market, so it catches the rebound.

I tested it on two of my strategies separately:

| | Settings chosen on training | Training Sharpe | Test Sharpe | Passed? |
|---|---|---|---|---|
| **A. Dual momentum + core** | 50% core, 60/40 inside | 0.64 → **0.75** | **1.07** → 0.99 | no |
| **B. Sector rotation + core** | 25% core, 40/60 inside | 0.69 → **0.78** | 0.68 → 0.69 | technically yes, by 0.01 |

**Headline result:** both looked better in training, but neither really beat the original in the test (A lost, B was 0.01 higher, which is noise). The core catches more of each rebound, but it also loses more in crashes, so the overall result is a trade-off, not an improvement.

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

- **Core:** a fixed mix of SPY (stocks) and IEF (Treasuries). It never leaves the market, so it always catches the rebound.
- **Satellite:** the momentum strategy. It protects in long crashes.

Rebalance back to the chosen split every month. The two are weak at different times: a stock/bond mix is bad in a long crash but good in a rebound, and momentum is the opposite.

## How I chose the settings (as an optimisation problem)

I set it up like a BT1101 optimisation problem, on training data only (2008-2018):

| | |
|---|---|
| **Decision variables** | x1 = how much money goes to the core (25%, 50%, 75%). x2 = how much of the core is stocks (40%, 60%, 80%, 100%) |
| **Objective** | Maximise training Sharpe |
| **Constraints** | Upside capture ≥ 50%, downside capture ≤ 50% |

**Upside capture:** in months when SPY went up, how much of SPY's average gain the strategy caught. **Downside capture:** in months when SPY went down, how much of SPY's average loss it took. So the rule is "catch at least half of the rises, take at most half of the falls".

Why these constraints:
- **Without constraints, the optimiser picks a bond portfolio.** The highest training Sharpe was 80% core with only 20% stocks (Sharpe 1.01), but its 2009 rebound was only 9%, worse than the original. 2008 to 2018 was a falling-rate period, so bonds looked great. That's not what this strategy is for.
- **I used every month, not one event.** My first idea was to use the 2009 rebound and the 2008 drop as constraints. But that's one rebound and one crash, so a setting could pass just by luck. Capture ratios use all 120+ training months.
- **I wrote down the 50% thresholds before computing any capture ratio**, so I couldn't pick numbers that made a certain setting win.

Sharpe is a ratio, not linear, so I couldn't use a linear program (lpSolve). With only 12 candidates, I checked every one, like the corner-point method (`optimize_core.py`).

### Why only 12 options, and not decimals or a finer grid?

A fair question: if I'm optimising, why not let x1 and x2 be any number, like 47.3%? I tried a 10% grid (99 options per base, `fine_grid_check.py`) to see what changes. I kept the 12 options for three reasons:

1. **The top is flat.** On the 10% grid, the best 6 options for dual momentum all had training Sharpe between 0.76 and 0.80. For sector rotation it was 0.78 to 0.82. A gap of 0.04 is far smaller than the noise in a Sharpe ratio over 10 years (about 0.3), so "the best" on a fine grid is basically picked by luck.
2. **The fine-grid winners sit right on the constraint line.** For dual momentum, all 6 had upside capture between 50.7% and 51.3%, just above the 50% limit. A small change in the data would push them out of the feasible region. That's a fragile answer.
3. **More options means more overfitting.** The more settings I try, the more likely one of them looks good in training just by chance.

To show this isn't just theory, here are the test results of the fine-grid top 6 for dual momentum. I only looked at these after my setting was locked, they weren't used to choose anything:

| Core share | Stocks in core | Training Sharpe | Test Sharpe |
|---|---|---|---|
| 60% | 50% | 0.80 | 0.93 |
| 70% | 50% | 0.80 | 0.87 |
| 50% | 50% | 0.79 | 0.97 |
| 80% | 50% | 0.79 | 0.80 |
| 40% | 50% | 0.77 | 1.01 |
| 90% | 50% | 0.76 | 0.73 |
| **My choice: 50%** | **60%** | 0.75 | **0.99** |

The fine-grid "best" (0.80 in training) got 0.93 in the test, lower than my simpler choice (0.99). And the training ranking doesn't match the test ranking at all. For sector rotation every option landed between 0.69 and 0.72 in the test, so a finer grid wouldn't have helped there either.

---

## A. Dual momentum + core

### Big picture

![Dual momentum + core vs benchmarks](../../reports/core_satellite/dm_core_vs_benchmarks.png)

| Test 2019-2026 | Sharpe | CAGR | Max drawdown |
|---|---|---|---|
| Dual momentum + core | 0.99 | 12.9% | -15.8% |
| Dual momentum (original) | **1.07** | 14.9% | **-12.8%** |
| S&P 500 (SPY) | 0.79 | **17.2%** | -33.7% |
| 60/40 | 0.71 | 10.7% | -21.2% |

### Choosing the settings

![Dual momentum: choosing the core](../../reports/core_satellite/optimize_dm.png)

- 4 of the 12 points are feasible (black). All the 40% stock options are below the blue line: they don't catch enough of the rises.
- Best feasible point: **50% core, 60/40 inside**, Sharpe 0.75.
- Upside capture went from 50.1% to 55.8%, downside capture from 37.9% to 43.7%. Catches more of the rises, takes more of the falls.

### Training vs test

![Dual momentum: original vs core](../../reports/core_satellite/vs_original_dm.png)

| | Training Sharpe | Test Sharpe | Test max drawdown |
|---|---|---|---|
| Dual momentum | 0.64 | **1.07** | **-12.8%** |
| + core | **0.75** | 0.99 | -15.8% |

Better in training, worse in the test. **Did not pass.**

### Key events

| Event | Dual momentum | + core | SPY |
|---|---|---|---|
| 2008 crash | **+2.0%** | -13.7% | -46.4% |
| 2009 rebound | 11.2% | **22.9%** | 67.4% |
| COVID crash | **-6.4%** | -12.5% | -33.7% |
| COVID rebound | 19.0% | **25.1%** | 57.4% |
| 2022 inflation year | **-9.5%** | -13.0% | -18.2% |
| 2023 rally | 11.3% | **14.0%** | 26.2% |

The 2009 rebound doubled, but the 2008 crash went from +2% to -14%. Every rebound better, every crash worse.

---

## B. Sector rotation + core

### Big picture

![Sector rotation + core vs benchmarks](../../reports/core_satellite/sector_core_vs_benchmarks.png)

| Test 2019-2026 | Sharpe | CAGR | Max drawdown |
|---|---|---|---|
| Sector rotation + core | 0.69 | 8.5% | -11.6% |
| Sector rotation (original) | 0.68 | 8.9% | **-10.7%** |
| S&P 500 (SPY) | **0.79** | **17.2%** | -33.7% |
| 60/40 | 0.71 | 10.7% | -21.2% |

### Choosing the settings

![Sector rotation: choosing the core](../../reports/core_satellite/optimize_sector.png)

- 4 of the 12 points are feasible. Best: **25% core, 40/60 inside** (more bonds than stocks), Sharpe 0.78.
- Something I didn't expect: sector rotation's upside capture was **already 56%** before adding any core. So the "at least 50%" rule didn't push it to catch more of the rises. The optimiser picked a bond-heavy core, and upside capture actually **fell** to 52.4%.
- What this means: on an average month, sector rotation isn't slow at all. The slow rebound only happens in a few periods right after big crashes, and a monthly average hides those few periods.

### Training vs test

![Sector rotation: original vs core](../../reports/core_satellite/vs_original_sector.png)

| | Training Sharpe | Test Sharpe | Test max drawdown |
|---|---|---|---|
| Sector rotation | 0.69 | 0.68 | **-10.7%** |
| + core | **0.78** | 0.69 | -11.6% |

Better in training, 0.01 higher in the test, slightly deeper drawdown. By my rule (higher Sharpe in both periods) this **technically passes**, but 0.01 is far inside the noise, so I don't count it as a real improvement.

### Key events

| Event | Sector rotation | + core | SPY |
|---|---|---|---|
| 2008 crash | **+0.6%** | -3.9% | -46.4% |
| 2009 rebound | 12.1% | **14.4%** | 67.4% |
| COVID crash | **-9.5%** | -9.7% | -33.7% |
| COVID rebound | 13.4% | **15.1%** | 57.4% |
| 2022 inflation year | **-7.1%** | -9.3% | -18.2% |
| 2023 rally | 2.9% | **5.2%** | 26.2% |

Same pattern as A, but smaller, because the core is small and mostly bonds.

---

## A vs B

![Core + satellite vs earlier strategies](../../reports/core_satellite/cs_vs_earlier.png)

| | A. Dual momentum + core | B. Sector rotation + core |
|---|---|---|
| Core chosen | 50%, 60/40 | 25%, 40/60 |
| Training Sharpe vs original | 0.75 vs 0.64 | 0.78 vs 0.69 |
| Test Sharpe vs original | 0.99 vs **1.07** | 0.69 vs 0.68 |
| 2009 rebound vs original | **22.9%** vs 11.2% | 14.4% vs 12.1% |
| 2008 crash vs original | -13.7% vs **+2.0%** | -3.9% vs **+0.6%** |

Both gained about 0.1 Sharpe in training and lost it in the test. That's what overfitting to the training period looks like, even with careful constraints: 2008 to 2018 rewarded bonds, and the test period didn't.

## Can the core be "smart"?

The obvious next idea: only hold the core when the market isn't falling. I tested a "smart core" on dual momentum: hold the core only when SPY's last 2 months beat cash, otherwise sit in cash. It failed in training, so I never ran it on the test (`smart_core_check.py`).

![Why the core can't be smart](../../reports/core_satellite/smart_core.png)

| Training | Sharpe | 2008 crash | 2009 rebound |
|---|---|---|---|
| Dual momentum + core | **0.75** | -13.7% | **22.9%** |
| Dual momentum + smart core | 0.68 | **-1.8%** | 13.4% |

It avoided the crash but lost almost all the rebound gain. On 9 March 2009, the exact bottom, SPY's last 2 months were **-24%**, so the signal said "crash". It only turned back on in May, after SPY had already risen **30%**. At the start of a rebound, every signal that looks backwards still says "crash".

I also tried volatility targeting (cut exposure when volatility gets high). It barely changed anything, because momentum already gets out before volatility spikes, so I dropped it.

## Strengths

- **It does catch more of every rebound**, in both versions.
- **Simple.** One fixed split, rebalanced monthly.
- **The settings were chosen with written-down constraints**, not by picking the highest number.

## Limitations

- **No improvement in the test.** Both versions were better in training and not in the test.
- **More rebound always comes with more crash loss.**
- **One-event constraints aren't reliable.** Using the 2009 rebound as a rule would mean trusting one data point, so I didn't.
- **Monthly averages hide the rebound problem.** Capture ratios are more reliable, but they smooth out the few post-crash periods where the problem happens. There isn't a perfect metric here.
- **Training favours bonds.** 2008 to 2018 had falling rates, so any choice made on training leans towards bonds.

## Reflection

I spent a lot of time trying to make momentum catch rebounds: faster signals, canaries, shorting, a core, a smart core. They all failed for the same reason. At the bottom of a crash, the recent past looks terrible, so any rule built on past prices says "stay out" right when the rebound starts.

Setting it up as an optimisation problem taught me something new: **the constraints decide the answer, not the objective.** With no constraints the optimiser happily turned my strategy into a bond portfolio. With constraints based on one event, the answer could be luck. Even with careful constraints, the training period's bias (falling rates) still leaked in, and the gain disappeared in the test.

So my conclusion: **the slow rebound can't be fixed, only traded off**, and the simple original strategies are already a good balance. The value of this study is knowing exactly why.

## Files

```
strategies/bases.py                            the two base strategies and shared helpers
strategies/core_satellite/core_satellite.py    core + satellite weights (and the smart core)
strategies/core_satellite/optimize_core.py     choose the core: maximise Sharpe with capture constraints (training)
strategies/core_satellite/run_test.py          test period, run once
strategies/core_satellite/smart_core_check.py  why a "smart" core doesn't work (training)
strategies/core_satellite/fine_grid_check.py   why I didn't use a finer grid (10% steps)
```

Run from the project folder:

```bash
python3 strategies/core_satellite/optimize_core.py
python3 strategies/core_satellite/run_test.py
python3 strategies/core_satellite/smart_core_check.py
python3 strategies/core_satellite/fine_grid_check.py
```
