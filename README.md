# Trend-Following Backtest

I tested monthly ETF trend strategies the strict way: settings chosen on 2008 to 2018 only, locked, then run once on 2019 to 2026. One engine, one set of metrics, same costs, so every strategy is compared fairly.

## In 30 seconds

![Test period](reports/comparison/test_period.png)

| Strategy | Idea, and why I made it | Sharpe (train) | Sharpe (test) | Return per year (test) | Worst drop (test) |
|---|---|---|---|---|---|
| **[1A. Dual momentum](strategies/dual_momentum/)** | Hold the 4 strongest ETFs; any weaker than cash goes to cash. The classic trend rule, my starting point | 0.64 | **1.07** | 14.9% | -12.8% |
| [1B. Dual momentum, risk-weighted](strategies/dual_momentum/1B.md) | Same picks, but less money in the jumpy ones. To see if spreading risk inside the picks helps | 0.71 | 0.97† | 13.2% | -13.1% |
| **[2. Moving-average filter](strategies/ma_filter/)** | Each ETF keeps its 1/7 seat only if above its 10-month average. A simpler trend rule to compare with 1A | 0.48 | 0.85 | 8.8% | **-7.1%** |
| **[3. Sector rotation](strategies/sector_rotation/)** | 9 US sectors plus TLT, IEF, GLD; top 10, weaker than cash goes to cash. Does momentum work inside US stocks? | 0.69 | 0.68* | 8.9% | -10.7% |
| [4A. Dual momentum + core](strategies/core_satellite/4A.md) | 1A with 50% in a fixed 60/40 that never leaves the market. To fix 1A's slow rebound after crashes | 0.75 | 0.99 | 12.9% | -15.8% |
| [4B. Sector rotation + core](strategies/core_satellite/4B.md) | 3 with 25% in a fixed 40/60. The same fix for strategy 3 | 0.78 | 0.69 | 8.5% | -11.6% |
| [5. 60/40 with a momentum hedge](strategies/hedged_60_40/) | 60% stocks; the 40% goes to whichever hedges (bonds, gold, commodities) are working. Because bonds only hedged stocks from 2000 to 2021 | 0.51‡ | 0.98 | **15.2%** | -19.6% |
| **[6. 60/40 hedge + volatility scaling](strategies/vol_scaled_60_40/)** | Strategy 5, but the stock part shrinks when the market gets jumpy. Because 5 still lost as much as a 60/40 in crashes | 0.66 | 0.99 | 13.1% | -14.6% |
| S&P 500 (SPY) | Buy and hold | 0.47 | 0.79 | **17.2%** | -33.7% |
| 60/40 | 60% SPY, 40% IEF | 0.65 | 0.71 | 10.7% | -21.2% |

0.1% cost on every trade. Sharpe is measured on returns above cash (BIL). Test: Jan 2019 to Sep 2026. Numbers from `reports/headline.py`. Strategy 7 (stock momentum long/short) uses different data, so it has [its own section](#market-neutral-stock-momentum-longshort-100-years).

\* Strategy 3 was built in two steps. The first version (sectors only) scored 0.60 on the test, and the final version was made after seeing that, so its test is not fully clean.

† 1B was chosen on training before its test, but I decided to keep it as a version after seeing the test, because it lost less in 6 of 7 big selloffs.

‡ Strategy 5 lost to 60/40 in training (0.51 vs 0.65) at every setting, then beat it in the test and on 1992-2008 (0.61 vs 0.52). It's a trade-off: it wins when bonds stop working as a hedge.

**What I found:**

1. **Dual momentum held up out of sample, twice.** Its test Sharpe (1.07) beat SPY (0.79) with about a third of SPY's worst drop. On older data it had never seen (1992 to 2008) it did it again: 0.90 vs 0.43. And the same rules on 99 years of US industry data beat the stock market in every 20-year block. It made less money than SPY in booms, though. The point is less risk for each unit of return, not beating the market.
2. **The "go to cash" rule does most of the work.** Taking sector rotation apart showed that most of the protection comes from "if weaker than cash, hold cash". Picking the strongest assets added much less. A beta-control test agreed: with the market taken out (market neutral), dual momentum's Sharpe fell from 0.64 to 0.21. Its edge is *when* it holds stocks, not *which* ETF it picks.
3. **Spreading risk is a trade-off, not a fix.** Trend following is always late at the bottom, because every backward-looking signal still says "crash" there. Every way I spread the risk (a fixed core, weighting by risk) lost less in crashes and gained less in rallies. Training (2008 to 2018) had a long crash and falling rates, so it always looked better there.
4. **Small Sharpe differences can't be trusted, but more data helps.** Over 8 years a Sharpe ratio has noise of about ±0.5, so most gaps between my strategies are just noise. Testing on 15 and 99 extra years is what showed the edge over the market is real (next section).

## How do I know it's not luck?

### The problem: 8 years of test data can't prove much

A Sharpe ratio from 8 years is only an estimate. I resampled the test period's daily returns in one-month blocks, 5000 times ([`reports/bootstrap.py`](reports/bootstrap.py), [full table and chart](reports/comparison/bootstrap.md)):

| Test 2019-2026 | Sharpe | 95% range |
|---|---|---|
| 1A. Dual momentum | 1.07 | 0.50 to 1.66 |
| S&P 500 (SPY) | 0.79 | 0.11 to 1.53 |
| **Gap** | **0.28** | **-0.31 to 0.80** |

The gap's range includes zero, so on these 8 years alone I can't say dual momentum beat the market. The only fix is more data, so I tested the same rules on two longer periods.

### Evidence 1: 1992 to 2008, data I had never looked at

ETFs didn't exist yet, so I used index funds that track the same markets (gold left out, no data that far back). Rules unchanged and written down before downloading. [Details](strategies/dual_momentum/#checking-on-older-data-1992-to-2008).

![1A on older data](reports/dual_momentum/long_history.png)

| Nov 1992 to May 2008 | Sharpe | CAGR | Worst drop |
|---|---|---|---|
| **1. Dual momentum (no gold)** | **0.90** | **13.2%** | **-13.6%** |
| S&P 500 (VFINX) | 0.43 | 10.0% | -47.5% |
| 60/40 | 0.52 | 8.8% | -24.0% |

In the dot-com crash (2000 to 2002) it lost 1.9% while the S&P 500 lost 47.4%. The gap to the S&P 500 had a 95% range of 0.01 to 0.92: just above zero.

### Evidence 2: 99 years of US stocks

To get much more data without survivorship bias, I ran the same rules on Ken French's 10 US industry portfolios, which are built from every listed stock at the time, dead companies included (monthly, 1927 to 2026). Rules committed before running. [Details](strategies/dual_momentum/#checking-on-100-years-of-us-stocks).

![100 years](reports/dual_momentum/century_check.png)

| Every 20 years | Sharpe, my rules | Sharpe, market |
|---|---|---|
| 1927-1946 | **0.42** | 0.28 |
| 1947-1966 | **1.09** | 0.90 |
| 1967-1986 | **0.43** | 0.23 |
| 1987-2006 | **0.63** | 0.48 |
| 2007-2026 | **0.69** | 0.64 |
| **Whole period** | **0.62** | 0.44 |

It won in every block, holding anywhere from 1 to 10 industries gave a similar Sharpe (0.61 to 0.66), and over 99 years the gap to the market had a 95% range of 0.02 to 0.33.

### So

| Check | Years | Gap to the market | 95% range of the gap |
|---|---|---|---|
| ETF test, 2019-2026 | 7.75 | 0.28 | -0.31 to 0.80 (could be luck) |
| Older data, 1992-2008 | 15.5 | 0.47 | 0.01 to 0.92 |
| US industries, 1927-2026 | 99 | 0.18 | 0.02 to 0.33 |

The more data, the narrower the range, and it stays above zero. **The edge is real but modest:** about 0.2 of Sharpe over the market, mostly from losing less in crashes.

## Cross-asset hedges: when do bonds protect stocks?

A 60/40 portfolio assumes bonds go up when stocks fall. I checked how true that has been since 1986 (analysis only, nothing tuned, [`reports/hedges.py`](reports/hedges.py)).

![Stocks vs bonds correlation](reports/comparison/hedges.png)

| Average 1-year correlation, stocks vs long Treasuries | |
|---|---|
| 1980s | 0.30 |
| 1990s | 0.31 |
| 2000s | -0.19 |
| 2010s | -0.42 |
| 2020s | -0.04 |

Bonds were a hedge from about 2000 to 2021, but not before and not since. Even so, in the big crashes themselves long Treasuries went up in 9 of 11 selloffs. The two times they failed were both about inflation or oil:

| Selloff | Stocks | Long Treasuries | Commodities | Gold | Best hedge |
|---|---|---|---|---|---|
| 1990 Gulf War | -19.2% | -3.1% | **+37.4%** | | Commodities |
| 2000-02 dot-com | -47.4% | **+38.4%** | +6.7% | | Long Treasuries |
| 2007-09 GFC | -55.2% | **+25.1%** | -27.4% | +23.9% | Long Treasuries |
| 2020 COVID | -33.7% | **+14.2%** | -25.7% | -3.6% | Long Treasuries |
| 2022 inflation | -24.5% | -29.3% | **+21.4%** | -7.3% | Commodities |

All 11 selloffs are in [`reports/comparison/hedges.md`](reports/comparison/hedges.md).

**Where strategy 1 hid.** In growth scares it held bonds (42% in 2007-09, 39% in 2000-02). In 2022 it held no bonds at all, and had 48% in cash and 22% in commodities instead. That's the real difference from 60/40: **60/40 assumes the hedge, momentum checks which hedge is working.** It only finds out with a lag, though, so in a fast crash it still gets hit first.

I turned this into [strategy 5](strategies/hedged_60_40/): a 60/40 whose 40% goes to whichever hedges are working. It beat 60/40 in 2 of 3 periods and lost much less in 2022, but it lost about as much as 60/40 in the big crashes. The 60% in stocks decides the crash loss, not the hedge next to it.

So the fix had to be holding less stock in dangerous times. Adding **volatility scaling** ([strategy 6](strategies/vol_scaled_60_40/): cut the stock part when SPY gets jumpy) beat the 60/40 in all three periods and lost less than strategy 5 in all 7 selloffs (2008: -12.5% vs -29.2%).

## Market neutral: stock momentum long/short (100 years)

My beta-control test showed that with 7 ETFs, almost nothing is left once the market is taken out. Hedge funds run momentum market neutral across thousands of stocks instead, so I tested that too ([strategy 7](strategies/stock_momentum/)): every month, long the 10% of US stocks with the best past year and short the worst 10%, using Ken French's data (every listed stock, dead ones included, so no survivorship bias). Rules locked before downloading.

![Stock momentum long/short](reports/stock_momentum/long_short.png)

| Sharpe, before trading costs | Same split as my other strategies (test 2019-2026) | 100-year split (test 1976-2026) |
|---|---|---|
| **7B. Long/short + volatility scaling** | 0.29 | **0.71** |
| 7A. Long/short | 0.18 | 0.48 |
| US stock market | **0.85** | 0.56 |

Over 100 years it works: market neutral (correlation -0.36), and volatility scaling cut its crashes after market bottoms (2009: -74% down to -21.9%). Both splits picked the same setting. **But on the same years as my other strategies it lost clearly to the market:** stock momentum has been weak since 2008. A long backtest doesn't promise the edge is still there.

## Why I built this

I joined a hackathon where we built an AI trading agent. My bot depended too much on AI for the strategy and the backtest, and it didn't work well in the end. So I wanted to learn backtesting myself and build something simple that I understand.

Each strategy folder has its own README with the method, how the settings were chosen, results and limitations.

## Dropped experiments

| Experiment | What I tried | Test Sharpe | Why I dropped it |
|---|---|---|---|
| [DAA (canary momentum)](strategies/daa/) | Two "canary" ETFs decide when to hide (Keller and Keuning, 2018) | 0.07 original, 0.45 with a better canary* | Its canaries only worked in some eras (BND failed once rates rose), and its 12-ETF basket lost to US stocks in both periods. Taking it apart showed no part works on my data |

\* The better canary was chosen after seeing the original's test, so it's not a clean test.

## How every strategy is tested

| Rule | What it means |
|---|---|
| **Same data** | Daily prices adjusted for dividends, from Yahoo Finance |
| **Same split** | Settings chosen on Jun 2008 to Dec 2018 only, then locked and tested on Jan 2019 to Sep 2026 (see below) |
| **Test run once** | Strategies 1, 1B, 2, 4A and 4B were tested once. Strategy 3's final version was not (see * above), and neither was the DAA fix (see Dropped experiments) |
| **No look-ahead** | Signals use month-end closes, trades happen on the next month's first trading day |
| **Same costs** | 0.1% on every dollar traded |

**Why the test stops in September 2026.** Ken French's stock data (strategy 7 and the 100-year check) ends in September 2026, so I cut every data set at 30 September 2026 (`DATA_END` in `config.py`). That way every strategy covers exactly the same test months. To be honest about the effect: October to December 2026 had a selloff, so cutting it made the numbers look better. With data to early December, dual momentum's test Sharpe was 0.96 instead of 1.07, SPY's 0.74 instead of 0.79, and the max drawdowns were the same.

The ETF pool for each strategy:

| Strategy | ETFs |
|---|---|
| 1. Dual momentum | SPY, QQQ, EFA, TLT, IEF, GLD, DBC, cash (BIL) |
| 2. MA filter | same as strategy 1 |
| 3. Sector rotation | XLK, XLF, XLE, XLV, XLY, XLP, XLI, XLU, XLB, TLT, IEF, GLD, cash (BIL) |
| DAA (dropped) | canaries VWO, BND (later HYG + BND); offensive SPY, IWM, QQQ, VGK, EWJ, VWO, VNQ, DBC, GLD, TLT, HYG, LQD; defensive SHY, IEF, LQD |
| 4. Core + satellite | the strategy's own ETFs plus SPY and IEF for the 60/40 core |

## How to run

Requires Python 3.10 or newer. Run everything from the project folder.

```bash
git clone https://github.com/limrongchen/trend-following-backtest.git
cd trend-following-backtest
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python3 data/download.py                         # download prices into data/ (add --force to re-download)
python3 data/download_long.py                    # stand-in funds for 1992-2008
python3 data/download_french.py                  # Ken French's industry data (see the file if it's blocked)
bash run_all.sh                                  # rebuild every table and chart (about 5 minutes)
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
python3 strategies/stock_momentum/long_short.py  # strategy 7: stock momentum long/short, 1928-2026
```

The price data is not included in the repo. Run `data/download.py` first.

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
data/download_long.py      stand-in index funds for the older-data check (1992-2008)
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
strategies/stock_momentum/  strategy 7: stock momentum long/short on Ken French's data, 1928-2026
```

## Notes

The idea comes from Gary Antonacci's dual momentum. I built the code and the testing myself while learning, with Claude as a tutor.

This is a learning project, not investment advice.
