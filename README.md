# Trend-Following Backtest

I built a few trend-following strategies with ETFs and tested them properly. I picked all the settings using only 2008 to 2018, locked them, and then ran 2019 to 2026 once to see if they actually work. Every strategy uses the same backtest engine, the same costs and the same numbers, so they can be compared fairly.

## Quick summary

![Test period](reports/comparison/test_period.png)

| Strategy | Version | Idea, and why I made it | Sharpe (train) | Sharpe (test) | Return per year (test) | Worst drop (test) |
|---|---|---|---|---|---|---|
| **1. Dual momentum** | **[1A. Basic](strategies/dual_momentum/)** | Hold the 4 strongest ETFs; any weaker than cash goes to cash. The classic trend rule, my starting point | 0.64 | **1.07** | 14.9% | -12.8% |
| | [1B. Risk-weighted](strategies/dual_momentum/1B.md) | Same picks, but less money in the jumpy ones. To see if spreading risk inside the picks helps | 0.71 | 0.97† | 13.2% | -13.1% |
| **[2. Moving-average filter](strategies/ma_filter/)** | | Each ETF keeps its 1/7 seat only if above its 10-month average. A simpler trend rule to compare with 1A | 0.48 | 0.85 | 8.8% | **-7.1%** |
| **[3. Sector rotation](strategies/sector_rotation/)** | | 9 US sectors plus TLT, IEF, GLD; top 10, weaker than cash goes to cash. Does momentum work inside US stocks? | 0.69 | 0.68* | 8.9% | -10.7% |
| **4. Core + satellite** | [4A. On dual momentum](strategies/core_satellite/4A.md) | 1A with 50% in a fixed 60/40 that never leaves the market. To fix 1A's slow rebound after crashes | 0.75 | 0.99 | 12.9% | -15.8% |
| | [4B. On sector rotation](strategies/core_satellite/4B.md) | 3 with 25% in a fixed 40/60. The same fix for strategy 3 | 0.78 | 0.69 | 8.5% | -11.6% |
| **[5. Momentum-hedged 60/40](strategies/hedged_60_40/)** | | 60% stocks; the 40% goes to whichever hedges (bonds, gold, commodities) are working. Because bonds only hedged stocks from 2000 to 2021 | 0.51‡ | 0.98 | **15.2%** | -19.6% |
| **[6. Volatility-scaled 60/40](strategies/vol_scaled_60_40/)** | | Strategy 5, but the stock part shrinks when the market gets jumpy. Because 5 still lost as much as a 60/40 in crashes | 0.66 | 0.99 | 13.1% | -14.6% |
| S&P 500 (SPY) | | Buy and hold | 0.47 | 0.79 | **17.2%** | -33.7% |
| 60/40 | | 60% SPY, 40% IEF | 0.65 | 0.71 | 10.7% | -21.2% |

All numbers include 0.1% cost per trade. Sharpe is measured on returns above cash (BIL). Test = Jan 2019 to Sep 2026. Numbers come from `reports/headline.py`.

\* Strategy 3 was built in two steps. The first version (sectors only) got 0.60 in the test, and I made the final version after seeing that. So its test isn't fully clean.

† I picked 1B on training before testing it, but I only decided to keep it as a separate version after seeing the test (it lost less in 6 of 7 big selloffs).

‡ Strategy 5 lost to 60/40 in training (0.51 vs 0.65) no matter what setting I used, but then beat it in the test and on 1992-2008 (0.65 vs 0.52). Basically it wins when bonds stop working as a hedge.

**What I found:**

1. **Dual momentum held up on data it had never seen, twice.** In the test it got a Sharpe of 1.07 vs SPY's 0.79, with about a third of SPY's worst drop. On older data (1992 to 2008) it did it again, 0.92 vs 0.43. On 99 years of US stocks, bonds and gold it beat the market in every 20-year block. It does make less than SPY in strong bull markets though. The point is less risk for the same return, not beating the market every year.
2. **Most of the work is done by the "go to cash" rule.** When I took sector rotation apart, most of the protection came from "if it's weaker than cash, just hold cash". Picking the strongest assets added a lot less. My beta-control test said the same thing: when I took the market out, dual momentum's Sharpe dropped from 0.64 to 0.21. So the edge is in *when* it holds stocks, not *which* ETF it picks.
3. **Spreading risk is a trade-off, not a fix.** Trend following is always late at the bottom of a crash, because every signal that looks backwards still says "crash" at that point. Every way I tried to spread the risk (a fixed core, weighting by risk) lost less in crashes but also made less in rallies. It always looked better in training, because 2008 to 2018 had a big crash and falling rates.
4. **Small Sharpe differences don't mean much, but more data helps.** Over 8 years a Sharpe ratio can be off by about ±0.5, so most of the gaps between my strategies are just noise. Testing on 34 and 99 years of data is what showed the edge over the market is real over long periods (next section). But on the 99-year data, which has fewer assets, dual momentum lost to the market in my test years. So part of its 2019-2026 win comes from which assets it could hold.

<!-- luck:start -->
## Is it luck?

A good test result could just be luck, so I checked. **Confidence** = out of 5000 made-up histories (made by reshuffling the real returns), how often the strategy had a higher Sharpe than the market. Bold = 95% or more. Each data set keeps the same assets for every period. [How this works, where the data comes from, and why some assets are missing](checks/).

![34 years vs the S&P 500](reports/proof/long_run.png)

**"Beating the S&P 500" can mean two things.** Over 34 years every strategy had a higher Sharpe than the S&P 500, so more return for the risk and much smaller crashes. But in actual money, only 1A ended up with more: $1 turned into $38 with dual momentum and $33 with the S&P 500. The others gave up some return so they'd fall a lot less.

| Strategy | Version | Test Sharpe (real ETFs) | Confidence, 8-year test | Confidence, 34 years (1992-2026) | Confidence, 99 years | 20-year blocks won (of 5) |
|---|---|---|---|---|---|---|
| **1. Dual momentum** | [1A. Basic](strategies/dual_momentum/README.md) | 1.07 | 82% | **97%** | **100%** | 5 |
|  | [1B. Risk-weighted](strategies/dual_momentum/1B.md) | 0.97 | 71% | **98%** | **100%** | 5 |
| **[2. Moving-average filter](strategies/ma_filter/README.md)** |  | 0.85 | 56% | 93% | **100%** | 5 |
| **[3. Sector rotation](strategies/sector_rotation/README.md)** |  | 0.68 | 30% | **98%** | **100%** | 5 |
| **4. Core + satellite** | [4A. On dual momentum](strategies/core_satellite/4A.md) | 0.99 | 87% | **100%** | **100%** | 5 |
|  | [4B. On sector rotation](strategies/core_satellite/4B.md) | 0.69 | 29% | **99%** | **100%** | 5 |
| **[5. Momentum-hedged 60/40](strategies/hedged_60_40/README.md)** |  | 0.98 | 90% | **99%** | **100%** | 4 |
| **[6. Volatility-scaled 60/40](strategies/vol_scaled_60_40/README.md)** |  | 0.99 | 83% | **99%** | **100%** | 4 |

- **Over long periods the confidence is high**: 93% to 100% on 34 years, and 99% to 100% on 99 years.
- **On the 8-year test by itself it isn't**: no strategy gets to 95%. 8 years is just too short to prove anything ([why](checks/README.md#what-confidence-means-here)).
- **The test-year win depends on the assets.** Dual momentum (1A, 1B, 4A) beat the market in 2019-2026 with ETFs and with the stand-in funds, but lost on the 99-year data (only US industries, one bond and gold). So part of the win came from being able to hold the Nasdaq, international stocks, long bonds and commodities.
- **Strategies 5 and 6 beat the market in the test years on all three data sets**, but in training they were only about even with a 60/40.

Details: [1. Real ETFs](checks/1_real_etfs.md) · [2. Stand-in funds 1992-2026](checks/2_stand_in_funds_1992_2026.md) · [3. 99 years](checks/3_hundred_years.md) · [4. Cross-asset hedges](checks/4_cross_asset_hedges.md)
<!-- luck:end -->

## Why I built this

I joined a hackathon where we had to build an AI trading agent. My bot relied too much on AI for both the strategy and the backtest, and it didn't really work in the end. So I wanted to actually learn backtesting myself and build something simple that I fully understand.

Each strategy folder has its own README with how it works, how I picked the settings, the results and the limitations.

## Each strategy: what I learned, and when I'd use it

This is just my own opinion after all the testing, not investment advice.

| Strategy | Version | What I learned | When I'd use it |
|---|---|---|---|
| **1. Dual momentum** | [1A. Basic](strategies/dual_momentum/) | Best overall. Highest test Sharpe (1.07), and the only one that made more money than the S&P 500 over 34 years ($38 vs $33). The downside is it's slow after crashes: +11.2% in the 2009 rebound when SPY made +67.4% | **If I could only pick one, this is it.** Good for someone who wants close to stock returns with much smaller crashes, and is ok with lagging when the market bounces back fast |
| | [1B. Risk-weighted](strategies/dual_momentum/1B.md) | Same picks, just less money in the jumpy ones. Lost less in 6 of 7 big selloffs but made a bit less (0.97) | If you care more about smaller drops than squeezing out the last bit of return |
| **[2. Moving-average filter](strategies/ma_filter/)** | | Smallest drop of everything I tested (-7.1%), but it only made about half of what the S&P 500 made. It also depends a lot on what cash pays | If not losing money is the main thing, like when you'll need the money soon. Works better when cash pays well, like since 2023 |
| **[3. Sector rotation](strategies/sector_rotation/)** | | Momentum inside US stocks only didn't work as well as momentum across different assets (test 0.68, below SPY). Its test also isn't fully clean | Only if you have to stay in US stocks. Otherwise 1A does the same thing better |
| **4. Core + satellite** | [4A. On dual momentum](strategies/core_satellite/4A.md) | Putting a fixed 60/40 next to 1A fixed the slow rebounds and gave the highest 34-year confidence (100%). The drops got slightly bigger though | If you're scared of missing rebounds and want something between a 60/40 and 1A |
| | [4B. On sector rotation](strategies/core_satellite/4B.md) | Same fix on strategy 3, but it couldn't make up for 3 being weaker (test 0.69) | I wouldn't use this one. 4A does the same thing better |
| **[5. Momentum-hedged 60/40](strategies/hedged_60_40/)** | | Picking the hedge only helps when bonds stop working (2022: -9.5% vs -16.6% for the 60/40). In training, when bonds worked fine, it lost to a normal 60/40 | If you already hold a 60/40 and you're worried about inflation or rates going up |
| **[6. Volatility-scaled 60/40](strategies/vol_scaled_60_40/)** | | Holding less stock when the market gets jumpy is what actually made crashes smaller (2008: -12.5% vs -29.2% for strategy 5). It beat the 60/40 in both training and test | **What I'd pick for someone who wants to always stay invested** but still not get hit too hard in crashes |

**In short:** 1A if you want growth with smaller crashes, 6 if you want to stay invested but safer, 2 if not losing money matters most.

## Dropped experiments

| Experiment | What I tried | Test Sharpe | Why I dropped it |
|---|---|---|---|
| [DAA (canary momentum)](strategies/daa/) | Two "canary" ETFs decide when to hide (Keller and Keuning, 2018) | 0.07 original, 0.45 with a better canary* | The canaries only worked in some periods (BND stopped working once rates went up), and its 12-ETF basket lost to US stocks in both periods. When I took it apart, none of the parts worked on my data |
| [Stock momentum long/short](strategies/stock_momentum/) (was strategy 7) | Long the 10% of US stocks that went up most in the past year, short the worst 10%, with volatility scaling (Ken French's data, every stock, monthly, before costs) | 0.29 vs the market's 0.85 | It worked for about 80 years (beat the market in every 20-year block until 2008) but it's been weak since then, in both training and test. It did make money in every crash (2008 +19%, 2022 +30%), so it could be useful next to other strategies, just not on its own |

\* I picked the better canary after seeing the original's test, so it's not a clean test.

## How every strategy is tested

| Rule | What it means |
|---|---|
| **Same data** | Daily prices adjusted for dividends, from Yahoo Finance |
| **Same split** | Settings chosen on Jun 2008 to Dec 2018 only, then locked and tested on Jan 2019 to Sep 2026 (see below) |
| **Test run once** | Strategies 1A, 1B, 2, 4A, 4B and 6 were tested once. Strategy 3's final version was not (see * above), strategy 5's training step was added after its first test (see [its page](strategies/hedged_60_40/)), and neither was the DAA fix (see Dropped experiments) |
| **No look-ahead** | Signals use month-end closes, trades happen on the next month's first trading day |
| **Same costs** | 0.1% on every dollar traded |

**Why the test stops in September 2026.** Ken French's stock data (used in the 99-year check) only goes up to September 2026, so I cut every data set at 30 September 2026 (`DATA_END` in `config.py`). That way every strategy covers exactly the same test months. To be fair, this made the numbers look a bit better, because October to December 2026 had a selloff. With data up to early December, dual momentum's test Sharpe was 0.96 instead of 1.07, SPY's was 0.74 instead of 0.79, and the max drawdowns didn't change.

The ETF pool for each strategy:

| Strategy | ETFs |
|---|---|
| 1. Dual momentum | SPY, QQQ, EFA, TLT, IEF, GLD, DBC, cash (BIL) |
| 2. MA filter | same as strategy 1 |
| 3. Sector rotation | XLK, XLF, XLE, XLV, XLY, XLP, XLI, XLU, XLB, TLT, IEF, GLD, cash (BIL) |
| DAA (dropped) | canaries VWO, BND (later HYG + BND); offensive SPY, IWM, QQQ, VGK, EWJ, VWO, VNQ, DBC, GLD, TLT, HYG, LQD; defensive SHY, IEF, LQD |
| 4. Core + satellite | the strategy's own ETFs plus SPY and IEF for the 60/40 core |
| 5 and 6. Hedged 60/40 | SPY, plus TLT, IEF, GLD, DBC as hedges, cash (BIL) |

## How to run

Requires Python 3.10 or newer. Run everything from the project folder.

```bash
git clone https://github.com/limrongchen/trend-following-backtest.git
cd trend-following-backtest
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python3 data/download.py                         # download prices into data/ (add --force to re-download)
python3 data/download_long.py                    # stand-in funds for 1992-2026 (gold futures from 2000)
python3 data/download_french.py                  # Ken French's industry data (see the file if it's blocked)
bash run_all.sh                                  # rebuild every table and chart (about 8 minutes)
python3 -m pytest tests                          # just the tests
```

Or step by step:

```bash
python3 backtest/run_benchmark.py                # S&P 500 and 60/40 benchmarks

python3 strategies/dual_momentum/param_search.py # strategy 1: settings search (training period)
python3 strategies/dual_momentum/run_test.py     # strategy 1: test period
python3 strategies/ma_filter/ma_search.py        # strategy 2: settings search (training period)
python3 strategies/ma_filter/run_ma_test.py      # strategy 2: test period, compared with everything
python3 strategies/sector_rotation/v2_sectors_hedge/compare_report.py  # strategy 3: report with tables and charts
python3 strategies/core_satellite/optimize_core.py  # strategy 4: choose the core (training)
python3 strategies/core_satellite/run_test.py       # strategy 4: test period

python3 reports/plot_results.py                  # save all charts
python3 reports/strategy_summary.py              # same summary tables for every strategy
python3 reports/headline.py                      # front page table and test-period chart
python3 reports/bootstrap.py                     # how sure am I about each Sharpe (block bootstrap)
python3 reports/hedges.py                        # when do bonds protect stocks (1986-2026)
python3 strategies/hedged_60_40/run_periods.py   # strategy 5: three periods
python3 strategies/vol_scaled_60_40/train_search.py  # strategy 6: volatility scaling (training)
python3 strategies/vol_scaled_60_40/run_test.py      # strategy 6: three periods
python3 strategies/stock_momentum/long_short.py  # dropped: stock momentum long/short, 1928-2026
python3 reports/proof_checks.py                  # every strategy on stand-in funds (1992-2026) and 99 years (1927-2026)
python3 reports/write_checks.py                  # writes the checks/ pages and the "Is it luck?" tables from those results
```

The price data is not included in the repo. Run `data/download.py` first.

Three files for the 99-year check have to be downloaded by hand and saved in `data/`:

| File | What | From |
|---|---|---|
| `ie_data.xls` | Robert Shiller's monthly 10-year Treasury yield since 1871 | [Shiller's Online Data](http://www.econ.yale.edu/~shiller/data.htm) |
| `GS10.csv` | the same yield after Shiller's file ends (Sep 2023) | [FRED, GS10](https://fred.stlouisfed.org/series/GS10) ("Download", CSV) |
| `gold_monthly.csv` | monthly gold price from 1960 (World Bank) | [datahub.io/core/gold-prices](https://datahub.io/core/gold-prices) (`monthly.csv`, renamed) |

## Project structure

Shared parts (used by every strategy):

```
config.py                  settings: ETF list, locked strategy settings, trading cost
run_all.sh                 rebuilds every table and chart in order, stops at the first error
tests/test_backtest.py     tests on made-up prices: engine, costs, no look-ahead, weights, metrics
data/download.py           download daily adjusted prices from Yahoo Finance
backtest/engine.py         runs a portfolio day by day, with trading costs
backtest/metrics.py        CAGR, volatility, Sharpe, max drawdown
backtest/trade_dates.py    month-end signal -> trade on the next month's first day
backtest/run_benchmark.py  S&P 500 and 60/40
reports/plot_results.py    makes every chart, saved in one folder per strategy:
                           reports/dual_momentum/, ma_filter/, sector_rotation/, comparison/
reports/check_years.py     2008 and 2022 returns of each ETF
reports/strategy_summary.py  training vs test, yearly returns and key events for each strategy
reports/headline.py        the table and chart at the top of this README
reports/bootstrap.py       95% ranges for every Sharpe ratio (block bootstrap)
reports/hedges.py          stock-bond correlation since 1986, every hedge in every big selloff
data/download_long.py      stand-in index funds for the older-data check (1992-2026)
reports/proof_checks.py    every strategy on stand-in funds and 99 years: older years, training, test, luck test
reports/write_checks.py    turns those results into the checks/ pages and the luck tables
checks/                    one page per check, with where the data comes from and why some assets are missing
data/download_french.py    Ken French's 10 industries and market factors, monthly from 1926
```

One folder per strategy (code + its own README):

```
strategies/dual_momentum/  strategy 1: blended momentum, top 4, cash check
strategies/ma_filter/      strategy 2: 10-month moving average, fixed 1/7 seats
strategies/sector_rotation/  strategy 3: sectors + bonds and gold (v1 = sectors only, v2 = final)
strategies/daa/             dropped experiment: DAA, a better canary, and taking it apart
strategies/core_satellite/  strategy 4: a fixed stock/bond core + a momentum strategy (4A dual momentum, 4B sector rotation)
strategies/bases.py         the two base strategies that strategy 4 builds on
strategies/hedged_60_40/    strategy 5: 60% stocks + a hedge picked by momentum each month
strategies/vol_scaled_60_40/ strategy 6: strategy 5 + volatility scaling on the stock part
strategies/stock_momentum/  dropped experiment: stock momentum long/short on Ken French's data, 1928-2026
```

## Reflection: what the whole project taught me

1. **Avoiding losers matters more than picking winners.** When I took sector rotation apart, most of the protection came from one simple rule: "if it's weaker than cash, hold cash". The moving-average filter (strategy 2) doesn't even try to pick winners, and it still had the smallest drop of anything I tested (-7.1%).
2. **How much risk you hold matters more than the signal.** Picking a better hedge (strategy 5) didn't make crashes smaller. Holding less stock when the market got jumpy (strategy 6) did: the 2008 crash went from -29.2% to -12.5%. The same idea also cut the dropped stock momentum strategy's 2009 loss from -74% to -22%.
3. **The training period can fool you.** 2008 to 2018 had falling rates, so anything holding bonds looked good. Strategy 5 lost to a 60/40 in training (0.51 vs 0.65) and then beat it in the test (0.98 vs 0.71). Something that wins in one kind of market can lose in another.
4. **8 years doesn't prove much.** On the 8-year test, dual momentum beat the S&P 500 in 82% of the resampled histories, which isn't really enough. On 34 years it was 97%, and on 99 years 100%. More data was the only thing that made me more confident.
5. **You have to define what "beating the market" means.** Over 34 years every strategy had a better Sharpe than the S&P 500, but only dual momentum actually made more money. Most of my strategies are about losing less, not making more.
6. **An edge can disappear.** Stock momentum beat the market in every 20-year block for 80 years, then stopped working after 2008. A long backtest doesn't guarantee the next 10 years.
7. **Write the rules down before you look.** Every time I chose something after seeing the test (strategy 3's final version, keeping 1B, the DAA fix), I had to point it out, and that result counts for less. Locking the settings in `config.py` and committing them first was the only way to know a result was real.

**What I want to try next:** real trading costs (spreads and slippage instead of a flat 0.1%), keep running the locked strategies on new months from October 2026 as a real out-of-sample test, and try combining a trend strategy with something that makes money in crashes.

## Notes

The idea comes from Gary Antonacci's dual momentum. I built the code and the testing myself while learning, with Claude as a tutor.

This is a learning project, not investment advice.
