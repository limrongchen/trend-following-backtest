# Strategy 1: Dual Momentum

Every month I hold the 4 ETFs with the strongest recent trend. If one of them is doing worse than cash, I hold cash instead.

**Headline result:** on the test period (2019 to 2026) it had a Sharpe of **1.07** vs 0.79 for the S&P 500, and its worst drop was **-12.8%** vs -33.7%.

There are two versions. **1A** is the main one, and most of this page is about it. **1B** is the same strategy with the money split by risk; it's at the end of this page in [1B: risk-weighted version](#1b-risk-weighted-version).

## Big picture: vs S&P 500 and 60/40

![Dual momentum vs benchmarks](../../reports/dual_momentum/dm_vs_benchmarks.png)

| Test 2019-2026 | Sharpe | CAGR | Max drawdown |
|---|---|---|---|
| **Dual momentum** | **1.07** | 14.9% | **-12.8%** |
| S&P 500 (SPY) | 0.79 | **17.2%** | -33.7% |
| 60/40 | 0.71 | 10.7% | -21.2% |

So it makes less money than just buying the S&P 500, but it falls a lot less. I see it as a safer plan, not a plan to beat the market on return.

## Vs my other strategies

![All strategies](../../reports/comparison/all_strategies.png)

| Test 2019-2026 | Sharpe | CAGR | Max drawdown |
|---|---|---|---|
| **1. Dual momentum** | **1.07** | **14.9%** | -12.8% |
| 2. MA filter | 0.85 | 8.8% | **-7.1%** |
| 3. Sector rotation | 0.68 | 8.9% | -10.7% |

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
| Sharpe | 0.64 | 1.07 |
| CAGR | 6.4% | 14.9% |
| Max drawdown | -14.1% | -12.8% |
| Sharpe vs 60/40 | about the same (0.65) | clearly better (0.71) |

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
| 2026 (to Sep) | 20.3% | 12.7% | 5.6% |

**Key events**

| Event | Dual momentum | SPY | 60/40 |
|---|---|---|---|
| 2008 crash (Sep 08 to Mar 09) | **+2.0%** | -46.4% | -27.7% |
| 2009 rebound (Mar to Dec 09) | 11.2% | **67.4%** | 35.3% |
| 2015-16 choppy market | -9.3% | -13.0% | **-5.4%** |
| COVID crash (Feb to Mar 20) | **-6.4%** | -33.7% | -18.7% |
| 2022 inflation year | **-9.5%** | -18.2% | -16.6% |
| 2023 AI rally | 11.3% | **26.2%** | 16.8% |

## Checking on older data: 1992 to 2008

My test period (2019 to 2026) is only 8 years, and I had looked at it many times while building other strategies. So I wanted a period that was **never looked at**. ETFs didn't exist yet, so I used the index fund or index that tracks the same market and goes back furthest. I wrote these rules into `config.py` before downloading anything:

- 1A unchanged: 3/6/12 blend, top 4, weaker than cash goes to cash, 0.1% cost
- each ETF replaced by its stand-in; anything without data from 1991 is left out
- start when every stand-in has 12 months of history, end in May 2008 (my training starts in June 2008)

| ETF | Stand-in | From |
|---|---|---|
| SPY | Vanguard 500 Index fund (VFINX) | 1985 |
| QQQ | Nasdaq-100 index (price only) | 1985 |
| EFA | Vanguard Europe + Pacific index funds, 50/50 | 1990 |
| TLT | Vanguard Long-Term Treasury fund (VUSTX) | 1986 |
| IEF | Vanguard Intermediate-Term Treasury fund (VFITX) | Oct 1991 |
| DBC | S&P GSCI commodity index | 1985 |
| BIL | 13-week T-bill yield | 1985 |
| GLD | gold futures only start in 2000, so **gold is left out** | |

![1A on older data](../../reports/dual_momentum/long_history.png)

| Nov 1992 to May 2008 | Sharpe | CAGR | Max drawdown |
|---|---|---|---|
| **1A. Dual momentum (no gold)** | **0.90** | **13.2%** | **-13.6%** |
| S&P 500 (VFINX) | 0.43 | 10.0% | -47.5% |
| 60/40 | 0.52 | 8.8% | -24.0% |

| Event | 1A | S&P 500 |
|---|---|---|
| 1998 LTCM / Russia | -8.0% | -18.8% |
| Dot-com crash (Mar 2000 to Oct 2002) | **-1.9%** | -47.4% |
| 2003-07 bull market | 83.0% | **119.2%** |

**How sure?** With the same block bootstrap as the main page (5000 runs), the gap between 1A and the S&P 500 had a 95% range of **0.01 to 0.92**, and 1A was higher in 98% of runs. That's the first time the gap is above zero at 95%. Against 60/40 it was -0.06 to 0.82 (1A higher in 96%).

What this tells me: the same rules, on 15 years nobody had tuned them on, in a very different market (a 1990s boom and a slow 3-year crash instead of 2008's fast one), gave the same pattern: almost nothing lost in the big crash, less gained in the boom. And it did it without gold.

**Limits.** The stand-ins aren't the real ETFs: the Nasdaq-100 and commodity series are indexes without dividends and couldn't be traded directly. And to be honest, my first run had a bug: it started in 1986, picking only from the stand-ins that already existed. That broke my own rule, so I fixed the code to wait for every stand-in, without changing the rule. Before the fix the Sharpe was 0.86, after it 0.90, so the conclusion didn't change.

## Checking on 100 years of US stocks

ETF data only goes back to the 1990s at best. To really test the rules I needed much more data, but individual stocks have a trap: if you use today's list of companies, the ones that went bust are missing (survivorship bias). So I used Ken French's **10 industry portfolios**, which are built from every NYSE, AMEX and NASDAQ stock at the time, dead companies included, with monthly returns from 1926.

I wrote the rules into `config.py` and committed them before running anything:
- strategy 1 rules unchanged: 3/6/12 blend, top 4, weaker than cash goes to cash, 0.1% cost
- report the whole period and every 20-year block
- show top 1 to 10, only to see if the result depends on how many I hold, not to pick one
- a proper split inside the 100 years: pick N on 1927-1975, test once on 1976-2026

This is different from the ETF version in one way: everything here is stocks, so in a crash the only place to hide is cash.

![100 years](../../reports/dual_momentum/century_check.png)

| Aug 1927 to Sep 2026 | Sharpe | CAGR | Max drawdown |
|---|---|---|---|
| **Strategy 1 rules, top 4 of 10 industries** | **0.62** | **11.9%** | **-64.8%** |
| US stock market | 0.44 | 10.2% | -83.7% |

**Every 20 years:**

| Years | Sharpe, my rules | Sharpe, market | Max drawdown, my rules | Max drawdown, market |
|---|---|---|---|---|
| 1927-1946 | **0.42** | 0.28 | **-64.8%** | -83.7% |
| 1947-1966 | **1.09** | 0.90 | **-16.8%** | -23.1% |
| 1967-1986 | **0.43** | 0.23 | **-14.6%** | -46.5% |
| 1987-2006 | **0.63** | 0.48 | **-25.4%** | -45.0% |
| 2007-2026 | **0.69** | 0.64 | **-21.0%** | -50.3% |

Higher Sharpe and smaller drop in all 5 blocks.

**Does it depend on holding 4?** No. Over the whole period, top 1 to top 10 all had a Sharpe between 0.61 and 0.66. Holding more just means smaller drops and less return. So the result isn't coming from one lucky setting.

**Proper split.** On 1927-1975, top 1, 3, 5, 6, 7, 8, 9 and 10 were all within 0.05 of the best, so the middle of that group was top 6. On 1976-2026 (run once), top 6 and top 4 both had a Sharpe of 0.62, against 0.55 for the market, with half the drawdown (-25.8% and -25.4% vs -50.3%).

**How sure?** The gap to the market over 99 years had a 95% bootstrap range of **0.02 to 0.33**, and my rules were higher in 99% of runs. With this much data the range is much narrower than with 8 years.

**What this tells me.** The edge is real but modest: about 0.2 of Sharpe over the market, every era, mostly by losing less in crashes. It didn't save it from 1929-32 (-65%), because with only stocks and a monthly signal there was nowhere to hide early enough. That's also why the ETF version, with bonds and gold in the pool, has much smaller drops.

## Where does the edge come from? A beta-control test

Many hedge funds control their **beta** (how much they move with the market): they hold their picks and short the market so that the market's ups and downs mostly cancel out. I tried that on 1A to see what's left.

**The rule** (written into `config.py` before running): every month-end, estimate the beta to SPY of the portfolio I'm about to hold, using the last 63 days of prices, then short SPY to bring it to a target. The short proceeds sit in cash. Targets tried on training: 0 (market neutral), 0.25 and 0.5. It only goes to the test if it beats 1A on training.

| Training 2008-2018 | Sharpe | CAGR | Max drawdown | Actual beta |
|---|---|---|---|---|
| **1A, no control** | **0.64** | **6.4%** | **-14.1%** | 0.20 |
| Target beta 0 (market neutral) | 0.21 | 1.4% | -15.3% | 0.01 |
| Target beta 0.25 | 0.44 | 3.6% | -23.1% | 0.25 |
| Target beta 0.5 | 0.49 | 5.6% | -34.1% | 0.50 |

All three lost to 1A, so I never ran them on the test. But the result explains where 1A's edge comes from:

- **1A's beta isn't fixed.** It averages only 0.20, but it's high in bull markets (holding stocks) and close to zero in crashes (holding bonds, gold or cash). That moving beta is the edge.
- **A fixed beta destroys it.** To keep beta at 0.5, the control has to *buy* SPY in a crash, exactly when 1A has stepped out. The drawdown went from -14.1% to -34.1%.
- **Market neutral leaves very little.** Take the market out completely and the Sharpe drops to 0.21. So most of 1A's return comes from *when* it holds stocks, not from *which* ETF it picks.

That fits everything else I found: the "go to cash" rule does most of the work (strategy 3), and crash losses depend on how much stock you hold (strategy 5). Market-neutral funds can make it work because they pick among thousands of stocks, which gives them many small independent edges. With 7 ETFs there isn't enough left once the market is taken out.

## 1B: risk-weighted version

This came after [strategy 4](../core_satellite/). There I spread the risk between a momentum strategy and a fixed stock/bond core. Here I spread it inside dual momentum itself: a good momentum strategy shouldn't only look at return, risk matters too. Same pool, same top 4, same 3/6/12 blend, same cash rule, and only one thing changes.

### What I tried (training only)

Two ideas, and both together. Nothing was searched, volatility is always the last 3 months.

| Training 2008-2018 | Sharpe | Sharpe 2008-2013 | Sharpe 2014-2018 | Max drawdown |
|---|---|---|---|---|
| 1A. Original | 0.64 | 0.78 | 0.47 | -14.1% |
| R1. Rank by return ÷ volatility | 0.65 | 0.84 | **0.43** | -13.3% |
| **R2. Split the money by risk** | 0.71 | 0.84 | **0.55** | **-11.7%** |
| R3. Both | 0.74 | 0.91 | 0.53 | -11.9% |

- **R1** (risk-adjusted momentum, from Dudler, Gmür and Malamud 2015) got worse in the second half of training, so ranking by return ÷ volatility isn't stable on my data.
- **R2** was better in both halves, with a smaller drawdown. Instead of 25% each, the top 4 get money in proportion to 1 ÷ their volatility, so the jumpy ones get less.
- **R3** had the highest number, but the extra over R2 comes from R1, which wasn't stable. So I took R2 to the test. This became **1B**.

The reason I liked R2: volatility is easy to predict (a jumpy month is usually followed by another jumpy month), returns aren't. R2 doesn't need to predict anything.

### Test result

![1A vs 1B](../../reports/dual_momentum/risk_vs_original.png)

| | Training Sharpe | Test Sharpe | Test CAGR | Test max drawdown |
|---|---|---|---|---|
| 1A. Dual momentum | 0.64 | **1.07** | **14.9%** | **-12.8%** |
| 1B. Risk-weighted | **0.71** | 0.97 | 13.2% | -13.1% |
| S&P 500 (SPY) | 0.47 | 0.79 | 17.2% | -33.7% |

Better in training, worse in the test. **Did not pass.**

Almost all of the gap is 2020 (1A +20.0%, 1B +11.8%). QQQ is jumpy, so 1B held less of it (14.7% vs 22.9% on average) and more of IEF (26.5% vs 12.5%). That year QQQ made 48.4% and IEF made 10.0%.

### Why I still kept it

It lost less in 6 of the 7 big selloffs, in training and in the test:

| Selloff | 1A | 1B | SPY |
|---|---|---|---|
| 2008 crash (training) | +2.0% | **+6.6%** | -46.4% |
| 2011 euro crisis (training) | -4.8% | **-3.4%** | -18.6% |
| 2015-16 selloff (training) | -9.3% | **-5.7%** | -13.0% |
| 2018 Q4 (training) | -9.1% | **-7.7%** | -19.3% |
| COVID crash (test) | -6.4% | **-4.5%** | -33.7% |
| 2022 bear market (test) | **-9.2%** | -9.8% | -24.5% |
| 2025 April selloff (test) | -9.0% | **-6.9%** | -18.8% |

So 1B isn't a better momentum, it's a trade-off: less loss in selloffs, less gain in rallies. The test period had more big rallies than long crashes, so 1A won on Sharpe. Training had 2008, so 1B won there.

**To be honest about this:** the decision to keep 1B as a version was made after I saw its test. So I don't claim 1B is better than 1A. 1A stays the main strategy.

### What I learned from 1B

The Sharpe gap was +0.07 in training and -0.10 in the test. Both are much smaller than the noise in a Sharpe ratio over 8 to 10 years (about ±0.3). With this much data I can't tell apart two momentum strategies that are within 0.1 of each other. The selloff table is more convincing than the Sharpe number, because it's the same result 6 times out of 7.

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
strategies/dual_momentum/long_history.py     1A on stand-in funds, Nov 1992 to May 2008
strategies/dual_momentum/century_check.py    1A rules on Ken French's 10 industries, 1927-2026
strategies/dual_momentum/beta_control.py     short SPY to hold a target beta
strategies/dual_momentum/beta_train_search.py  beta targets 0 / 0.25 / 0.5 on training
strategies/dual_momentum/risk_weighting.py   1B: the risk versions (R1, R2 = 1B, R3)
strategies/dual_momentum/risk_common.py      shared setup for the 1B scripts
strategies/dual_momentum/risk_train_check.py 1B: the 3 versions on training, and both halves
strategies/dual_momentum/risk_test.py        1B: test period, selloffs, chart
reports/strategy_summary.py                training vs test, yearly returns, key events
```

Run from the project folder:

```bash
python3 strategies/dual_momentum/param_search.py
python3 strategies/dual_momentum/run_test.py
python3 reports/strategy_summary.py
python3 strategies/dual_momentum/long_history.py   # needs: python3 data/download_long.py
python3 strategies/dual_momentum/century_check.py  # needs: python3 data/download_french.py
python3 strategies/dual_momentum/risk_train_check.py
python3 strategies/dual_momentum/risk_test.py
```
