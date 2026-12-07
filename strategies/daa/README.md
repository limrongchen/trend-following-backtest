# Strategy 4: DAA (dropped)

DAA (Keller and Keuning, 2018) watches two "canary" assets. If they look bad, it moves money into safe assets.

**Result: I dropped it.** It looked great in training but lost to the S&P 500 in the test. I tried to fix it, then took it apart, and found no part of it that works on my data.

## Big picture: vs S&P 500 and 60/40

![DAA vs benchmarks](../../reports/daa/daa_vs_benchmarks.png)

| Test 2019-2026 | Sharpe | CAGR | Max drawdown |
|---|---|---|---|
| DAA original | 0.06 | 2.8% | -27.0% |
| DAA with a better canary* | 0.41 | 6.1% | -18.4% |
| S&P 500 (SPY) | **0.74** | **16.1%** | -33.7% |
| 60/40 | 0.67 | 10.2% | -21.2% |

\* Made after seeing the original's test, so it's not a clean test.

## Vs my other strategies

![DAA vs earlier strategies](../../reports/daa/daa_vs_earlier.png)

| Test 2019-2026 | Sharpe | Max drawdown |
|---|---|---|
| 1. Dual momentum | **0.96** | -12.8% |
| 2. MA filter | 0.76 | **-7.1%** |
| 3. Sector rotation | 0.67 | -10.7% |
| 4. DAA (better canary) | 0.41 | -18.4% |

Last on both.

## How it works

Think of a coal mine. Miners took a canary underground because the bird reacts to bad air before people do.

DAA does the same with two ETFs it never buys, it only watches them:
- **VWO** (emerging markets): usually the first to fall when investors get scared.
- **BND** (US bonds): falls when interest rates go up.

Every month:
1. **Check the canaries.** If one looks bad (its recent trend is negative), move money to safety.
2. **If it's safe:** hold the strongest of 12 ETFs (US, Europe, Japan, emerging markets, real estate, commodities, gold, bonds).
3. **If it's not:** hold the strongest of short Treasuries (SHY), medium Treasuries (IEF) or corporate bonds (LQD).

Why I tried it: all my earlier strategies only get out **after** their own assets have fallen. The canary is supposed to warn **before**.

How I chose the settings: on training (2008-2018), the version that hides when **just one** canary is bad won every comparison. I locked that one before the test.

## Step 1: test the original

**What happened:** Sharpe **0.94** in training, **0.06** in the test. The best setting in training became the worst in the test.

**Why:** the canaries kept saying "hide", but the market went up instead (`why_hiding.py`).

| Test period: after the canary said "hide"... | Months | SPY next month |
|---|---|---|
| ...because only BND was bad | 17 | **+2.5%** |
| ...because both were bad | 20 | +1.9% |
| No alarm (stayed in the market) | 46 | +0.7% |

The alarms were wrong. And in every one of those 17 "only BND" months, stocks were actually still going up.

So what was BND warning about? **Interest rates.** BND is a bond, and bonds fall when rates rise. From 2008 to 2018 rates kept falling, so BND rarely went bad, and when it did, something really was wrong. From 2022 rates rose fast, so BND kept going bad even though there was no crash coming.

**What I learned:** a signal that worked in one era can mean something completely different in the next.

## Step 2: choose a better canary

**What I did:** tested 6 possible canaries, alone and in pairs (14 setups), on training only. Before looking, I wrote down what "good" means: right when it alarms, catches the big drops, doesn't alarm too often, and **works in both halves** of training (2008-13 and 2014-18).

![How I chose the canary](../../reports/daa/canary_search.png)

**What happened:** on the left, each row is one canary. Blue dot = first half, orange dot = second half. A long line means it only worked in one half. Most lines are long. The original canary VWO had a Sharpe of 1.17 in the first half and 0.19 in the second.

I picked the one with the best **worse half**: **HYG + BND** (HYG = junk bonds, which usually react when companies start to struggle). Short line, and no red on the right.

In the test it scored **0.41**, up from 0.06 (with the same structure, the original canaries scored 0.31). Better, but still far below SPY's 0.74.

**What I learned:** most canaries only work in certain years. Picking a stable one helps, but it doesn't fix the strategy.

## Step 3: take it apart

**What I did:** DAA has three parts. I tested each one against the simplest version of it, in both periods (`component_test.py`). Blue = DAA's part, grey = the simple version.

![DAA taken apart](../../reports/daa/component_test.png)

| Part | Compared with | Training | Test | Useful? |
|---|---|---|---|---|
| Canary (when to hide) | just holding SPY | wins | loses | not reliable |
| Picking the top 6 (what to hold) | holding all 12 | about the same | about the same | no |
| **The 12-ETF basket** | **just holding SPY** | **loses** | **loses** | **no** |
| Hiding in the best bond (where) | hiding in cash | wins | loses | not reliable |

**What happened:**
- **The basket is the real problem.** Even without any canary, holding DAA's 12 ETFs lost to SPY in both periods. Since about 2014, US stocks beat almost everything else, so a global basket falls behind.
- **The canary does one thing well:** it cut the worst drop by more than half in both periods (-21% vs SPY's -51% in training, -21% vs -34% in test). But it also sat out of 2022-2023 while SPY recovered.

**What I learned:** sometimes the part you're trying to fix isn't the part that's broken.

## Why I dropped it

1. Its basket loses to SPY in both periods, before any canary is even added.
2. The canary only works in some eras.
3. I already used the test period to fix it once. Fixing it again would be tuning it to the test.

## Strengths

- Cuts big drops a lot (the canary halved the max drawdown in both periods).
- The canary idea did work from 2008 to 2018.

## Limitations

- Canaries depend on the interest-rate era.
- The global basket loses to US stocks.
- Bonds aren't a safe place to hide when inflation is high (2022).

## Reflection

This one failed, and it taught me the most.

1. **The best setting in training can be the worst in the test.** I picked it carefully, with the same rule as before. It still went from 0.94 to 0.06, because the market changed. My rule protects me from lucky numbers, not from a new era.
2. **Find out why before you fix.** I thought the canary was the problem. When I took DAA apart, the bigger problem was the basket.
3. **Know when to stop.** Every fix after seeing the test is a bit of cheating. I made one fix, marked it as not clean, and stopped.

What I'm keeping: the canary really does cut big drops. I want to try it later as a safety layer on top of a strategy that already works.

## Files

```
strategies/daa/momentum_13612w.py   canary / ranking score (recent months count more)
strategies/daa/daa.py               canaries -> how much to defend -> what to hold
strategies/daa/train_search.py      choose the settings (training)
strategies/daa/run_test.py          step 1: test the original
strategies/daa/why_hiding.py        step 1: why it kept hiding
strategies/daa/canary_search.py     step 2: choose a better canary (training)
strategies/daa/run_canary_test.py   step 2: test the new canary
strategies/daa/component_test.py    step 3: take DAA apart
```

Run from the project folder:

```bash
python3 strategies/daa/train_search.py
python3 strategies/daa/run_test.py
python3 strategies/daa/why_hiding.py
python3 strategies/daa/canary_search.py
python3 strategies/daa/run_canary_test.py
python3 strategies/daa/component_test.py
```
