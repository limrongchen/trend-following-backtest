# Strategy 4: DAA (Defensive Asset Allocation), dropped

DAA is from Keller and Keuning (2018). Two "canary" assets decide how much to defend, and momentum decides what to hold.

**Headline result: I dropped it.** My best setting on training (Sharpe 0.94) became the worst on the test (0.06). I tried two fixes and then took the strategy apart piece by piece. No part of DAA beat the simple version in both periods, so it doesn't fit my data and I stopped here.

## Big picture: vs S&P 500 and 60/40

![DAA vs benchmarks](../../reports/daa/daa_vs_benchmarks.png)

| Test 2019-2026 | Sharpe | CAGR | Max drawdown |
|---|---|---|---|
| DAA original | 0.06 | 2.8% | -27.0% |
| DAA best attempt (canary HYG + BND)* | 0.41 | 6.1% | -18.4% |
| S&P 500 (SPY) | **0.74** | **16.1%** | -33.7% |
| 60/40 | 0.67 | 10.2% | -21.2% |

\* Built after seeing the original's test, so it's not a clean out-of-sample test.

Even my best attempt lost to both benchmarks on Sharpe. It only beat SPY on drawdown.

## Vs my other strategies

![DAA vs earlier strategies](../../reports/daa/daa_vs_earlier.png)

| Test 2019-2026 | Sharpe | CAGR | Max drawdown |
|---|---|---|---|
| 1. Dual momentum | **0.96** | **13.7%** | -12.8% |
| 2. MA filter | 0.76 | 8.1% | **-7.1%** |
| 3. Sector rotation | 0.67 | 8.7% | -10.7% |
| 4. DAA best attempt | 0.41 | 6.1% | -18.4% |

Last on every number.

## How it works

Three pools:

| Pool | ETFs | Job |
|---|---|---|
| Canary | VWO (emerging markets), BND (US bonds) | Not bought. Only used as a warning |
| Offensive (12) | SPY, IWM, QQQ, VGK, EWJ, VWO, VNQ, DBC, GLD, TLT, HYG, LQD | Held when things look fine |
| Defensive (3) | SHY, IEF, LQD | Where it hides |

At the end of every month:

1. **Score** every ETF with "13612W" momentum: (12 × 1-month return + 4 × 3-month + 2 × 6-month + 1 × 12-month) / 4. The last month counts the most, so it reacts faster than my 3/6/12 blend.
2. **Count bad canaries** (score ≤ 0). That decides how much goes to defense.
3. **Offensive part:** the top N offensive ETFs, equal weight.
4. **Defensive part:** the single best of SHY, IEF, LQD.
5. **Trade** on the first trading day of the next month.

The idea behind the canary is like a coal mine: the bird reacts to gas before the miners do. VWO usually falls first when investors get scared, and BND falls when rates go up. So the canaries should warn **before** the assets I hold start falling. My earlier strategies only react **after** their own assets have fallen.

## How I chose the settings, and why

On training only (Jun 2008 to Dec 2018), I searched two things: how many offensive ETFs to hold (top 1 to 12) and the "breadth": go fully defensive when **1** canary is bad, or only when **both** are.

| Top N | Breadth 1 | Breadth 2 |
|---|---|---|
| 1 | 0.72 | 0.54 |
| 4 | 0.78 | 0.69 |
| 6 | 0.77 | 0.72 (paper) |
| 9 | 0.87 | 0.83 |
| 11 | 0.91 | 0.88 |
| **12** | **0.94** | 0.89 |

- **Breadth 1 won in all 12 rows.** One row winning could be luck, all 12 is a pattern.
- **Sharpe went up as N went up**, same as in strategy 3. Picking the winners added little.

Same rule as before: the best was 0.94, and only top 11 and 12 were within 0.05 of it, so the middle of that group is **top 12, breadth 1**. I called this **B** and declared it my main setting before the test. I also kept the paper's own setting (**A**: top 6, breadth 2) as a reference.

## Step 1: the original failed

| | Training Sharpe | Test Sharpe | Test max drawdown |
|---|---|---|---|
| **B (mine, main)** | **0.94** | **0.06** | -27.0% |
| A (paper) | 0.72 | 0.39 | -21.5% |

The best setting in training became the worst in the test. B was the most sensitive (one bad canary and everything goes to defense), and that fitted 2008 to 2018 perfectly. It didn't fit what came next.

### Why it kept hiding

I checked what the canaries did (`why_hiding.py`).

**The alarms were wrong in the test.** After each alarm, SPY's next month:

| Test 2019-2026 | Months | SPY next month (avg) | SPY went up |
|---|---|---|---|
| Only BND bad | 17 | **+2.52%** | 71% |
| Both bad | 20 | +1.89% | 60% |
| Only VWO bad | 13 | +0.71% | 62% |
| No alarm | 46 | +0.73% | 63% |

In training, "both bad" was followed by SPY -1.39% on average, so the alarms worked there. In the test, every alarm was followed by SPY going **up**.

**BND was reacting to rates, not crashes.** In all 17 test months where only BND was bad, SPY's own trend was still positive, and IEF (Treasuries) was falling too. BND is a bond, so when rates went up from 2022 its score went negative. That's not a crash warning, that's just rising rates. From 2008 to 2018 rates kept falling, so BND was a good canary then.

**The hiding place lost money too.** In 2022 it mostly sat in short Treasuries (SHY) or corporate bonds (LQD), and those fell as well. It lost 14.6% that year while hiding.

## Fix 1: hide in a different place depending on which canary is bad

My idea: VWO bad means a growth scare, so hide in Treasuries (TLT, IEF, SHY). BND bad means rates are rising, so stay away from bonds and hide in SHY or cash (BIL). I wrote these rules down before running the test, and changed nothing else.

| | Training Sharpe | Test Sharpe |
|---|---|---|
| B original | 0.94 | 0.06 |
| B which-canary | 0.86 | **0.18** |
| A original | 0.72 | 0.39 |
| A which-canary | 0.77 | **0.46** |

![Which canary](../../reports/daa/which_canary.png)

It helped where I expected: 2022 lost less (B: -14.6% to -11.1%) because it hid in cash, and 2020 (the COVID year) went from +19.9% to +33.4% because it hid in TLT. But training drawdown got worse (TLT is volatile), and the big problem stayed. I changed **where** it hides, but the problem was **how often** it hides.

## Fix 2: choose a better canary

To fix "how often", I had to change the canary itself. I didn't want to just guess, so I set up a test on training only, and wrote the candidates and rules before looking:

- **Growth / risk canaries:** SPY, IWM (small caps), VWO, HYG (junk bonds)
- **Rates / inflation canaries:** BND, TIP (inflation-protected Treasuries)
- **Setups:** each one alone, and every pair of one growth + one rates (1 bad = 50% defense, 2 bad = 100%). 14 setups.
- **A good canary** is right when it alarms, catches the big drops, doesn't alarm too often, and works in **both halves** of training (2008-13 and 2014-18).

![How I chose the canary](../../reports/daa/canary_search.png)

The left side is the key. Most canaries only worked in one half. VWO, the original canary: Sharpe 1.17 in 2008-13 but 0.19 in 2014-18. TIP was the opposite: 0.46 then 1.25. So the real question isn't "which canary is best", it's "which era does it work in".

**Rule:** pick the setup whose **worse half** is best. HYG + BND (0.82) and VWO + TIP (0.81) tied, so I took the one that alarms less: **HYG + BND** (41% of months vs 52%). It has no red on the scorecard. HYG makes sense too: when companies start struggling, junk bonds usually react before stocks.

I declared HYG + BND the main one before the test, with three references:

| Test 2019-2026 | Sharpe | Max drawdown |
|---|---|---|
| **HYG + BND (main)** | **0.41** | -18.4% |
| Original VWO + BND (same structure) | 0.31 | -21.7% |
| HYG alone | 0.52 | -21.7% |
| HYG + TIP | 0.47 | -18.0% |

Better than the original, so choosing the canary properly worked. But still far below SPY (0.74). I didn't switch to "HYG alone" just because it scored higher here, that would be choosing with the test.

## Taking DAA apart

At this point I wanted to know if the problem was the canary at all. DAA has three pieces, so I tested each one against the simplest version of it, on both periods (`component_test.py`):

![DAA taken apart](../../reports/daa/component_test.png)

| Piece | DAA's version vs simple version (Sharpe) | Training | Test | Verdict |
|---|---|---|---|---|
| 1. Canary (when) | SPY timed by canary vs hold SPY | **0.81** vs 0.47 | 0.53 vs **0.74** | unstable |
| 2. Offensive (what) | top 6 by momentum vs all 12 equal | 0.34 vs **0.37** | **0.66** vs 0.61 | unstable, tiny gap |
| 2b. The basket | all 12 equal vs hold SPY | 0.37 vs **0.47** | 0.61 vs **0.74** | **loses in both** |
| 3. Defensive (where) | best bond vs just BIL | **0.80** vs 0.71 | 0.41 vs **0.44** | unstable |

- **The canary** kept SPY ahead until 2022. Then it sat out most of 2022 and 2023 while SPY recovered, and SPY passed it. One thing it did in both periods: cut the worst drop a lot (-21% vs -51% in training, -21% vs -34% in test).
- **Picking by momentum** made almost no difference, same as strategy 3.
- **The basket itself is the only clear result:** holding all 12 offensive ETFs lost to just holding SPY in both periods. From 2014, US stocks beat almost everything else, so a global basket falls behind even when it's fully invested.
- **Bonds vs cash** flips with the era. Cash had the smaller drawdown in both periods.

## Why I dropped it

No piece of DAA beat the simple version in both periods. The one stable finding is that its basket is worse than SPY. I already used the test period twice to fix it. Every extra fix after seeing the test makes the result less trustworthy, and it would turn into fitting the test. So I stopped.

## Strengths

- **It cuts big drops.** Even the canary alone cut the max drawdown by more than half in both periods.
- **The canary idea is real in some eras.** In 2008 to 2018 the alarms were right.
- **Fixing it taught me a method.** Choosing a canary with rules written before looking, judged on both halves of training.

## Limitations

- **Canaries depend on the era.** BND worked when rates fell and failed when rates rose. VWO and TIP each worked in only one half of training.
- **The global basket lost to US stocks** in both periods.
- **Bonds aren't safe in an inflation shock**, so the defensive pool failed in 2022.
- **Both fixes were made after seeing the test**, so even the 0.41 is weaker evidence than my other strategies' results.

## Reflection

This is the strategy I learned the most from, because it failed.

The first lesson: **the best setting in training can be the worst in the test.** Breadth 1 won all 12 rows in training, and I picked it with the same careful plateau rule as before. It still went from 0.94 to 0.06. The rule protects me from picking a lucky number. It doesn't protect me from the whole market changing. B was the most sensitive setting, so it fitted the falling-rate years best, and it was hurt the most when rates started rising.

The second lesson: **when something fails, find out why before fixing it.** My first guess was the hiding place, so I built the which-canary version. It helped, but only a bit. When I actually measured the alarms, the real problem was BND reacting to rates. Then when I took DAA apart, the biggest problem wasn't even the canary, it was the basket losing to SPY.

The third lesson is about when to stop. Every fix after seeing the test is a little bit of cheating. I made two, wrote them down as not clean, and then stopped and wrote down that it doesn't work. A failed strategy with an honest reason is more useful to me than a fixed one I can't trust.

What I'm keeping: the canary really did cut the big drops in both periods. I want to try it later as a **risk-control layer** on top of a strategy that already works, instead of as a full strategy.

## Files

```
strategies/daa/momentum_13612w.py      13612W momentum score
strategies/daa/daa.py                  canaries -> defense share -> offensive + defensive weights
strategies/daa/train_search.py         top N x breadth search (training)
strategies/daa/run_test.py             original, test period (B main, A reference)
strategies/daa/why_hiding.py           which canary triggers, were the alarms right
strategies/daa/which_canary_test.py    fix 1: hide by which canary is bad
strategies/daa/canary_search.py        fix 2: choose the canary on training only
strategies/daa/run_canary_test.py      fix 2: test period (HYG + BND main, 3 references)
strategies/daa/component_test.py       DAA taken apart, each piece vs a simple version
```

Run from the project folder:

```bash
python3 strategies/daa/train_search.py
python3 strategies/daa/run_test.py
python3 strategies/daa/why_hiding.py
python3 strategies/daa/which_canary_test.py
python3 strategies/daa/canary_search.py
python3 strategies/daa/run_canary_test.py
python3 strategies/daa/component_test.py
```
