# Trend-Following Backtest

I tested monthly ETF trend strategies the strict way: settings chosen on 2008 to 2018 only, locked, then run once on 2019 to 2026. One engine, one set of metrics, same costs, so every strategy is compared fairly.

## In 30 seconds

![Test period](reports/comparison/test_period.png)

| Strategy | Idea | Sharpe (train) | Sharpe (test) | Return per year (test) | Worst drop (test) |
|---|---|---|---|---|---|
| **[1. Dual momentum](strategies/dual_momentum/)** | Hold the 4 strongest ETFs; any weaker than cash goes to cash | 0.64 | **0.96** | 13.7% | -12.8% |
| **[2. Moving-average filter](strategies/ma_filter/)** | Each ETF keeps its 1/7 seat only if above its 10-month average | 0.48 | 0.76 | 8.1% | **-7.1%** |
| **[3. Sector rotation](strategies/sector_rotation/)** | 9 US sectors plus TLT, IEF, GLD; top 10, weaker than cash goes to cash | 0.69 | 0.67* | 8.7% | -10.7% |
| S&P 500 (SPY) | Buy and hold | 0.47 | 0.74 | **16.1%** | -33.7% |
| 60/40 | 60% SPY, 40% IEF | 0.65 | 0.67 | 10.1% | -21.2% |

0.1% cost on every trade. Sharpe is measured on returns above cash (BIL). Numbers from `reports/headline.py`.

\* Strategy 3 was built in two steps. The first version (sectors only) scored 0.60 on the test, and the final version was made after seeing that, so its test is not fully clean.

### Building on these: spreading the risk

After the three strategies, I tried to fix their weak spot (slow to come back after a crash) by spreading the risk in two ways.

| Version | How it spreads risk | Sharpe (train) | Sharpe (test) | What I learned |
|---|---|---|---|---|
| [4A. Dual momentum + core](strategies/core_satellite/) | 50% in a fixed 60/40 core that never leaves the market | 0.75 | 0.90 | More of every rebound, more of every crash |
| [4B. Sector rotation + core](strategies/core_satellite/) | 25% in a fixed core (40% stocks, 60% Treasuries) | 0.78 | 0.67 | Same, smaller |
| [1B. Dual momentum, risk-weighted](strategies/dual_momentum/#1b-risk-weighted-version) | The 4 picks get money by risk, less in the jumpy ones | 0.71 | 0.87 | Lost less in 6 of 7 big selloffs, gained less in rallies |

All three were better in training and not in the test, so none of them replaces the original. 1B was chosen on training, but I decided to keep it as a version after seeing its test, because of the selloff result.

**What I found:**

1. **Dual momentum held up out of sample, twice.** Its test Sharpe (0.96) beat SPY (0.74) with about a third of SPY's worst drop. On older data it had never seen (1992 to 2008) it did it again: 0.90 vs 0.43. And the same rules on 99 years of US industry data beat the stock market in every 20-year block. It made less money than SPY in booms, though. The point is less risk for each unit of return, not beating the market.
2. **The "go to cash" rule does most of the work.** Taking sector rotation apart showed that most of the protection comes from "if weaker than cash, hold cash". Picking the strongest assets added much less.
3. **Spreading risk is a trade-off, not a fix.** Trend following is always late at the bottom, because every backward-looking signal still says "crash" there. Every way I spread the risk (a fixed core, weighting by risk) lost less in crashes and gained less in rallies. Training (2008 to 2018) had a long crash and falling rates, so it always looked better there.
4. **Small Sharpe differences can't be trusted.** Over 8 years a Sharpe ratio has noise of about ±0.5 (next section). Most of the gaps between my strategies are smaller than that.

## How sure am I about these numbers?

A Sharpe ratio from 8 years of data is only an estimate. To see how much it could move, I resampled each strategy's daily returns in one-month blocks, 5000 times (`reports/bootstrap.py`).

![Bootstrap ranges](reports/comparison/bootstrap.png)

| Test 2019-2026 | Sharpe | 90% range | Runs where it beat SPY |
|---|---|---|---|
| 1. Dual momentum | 0.96 | 0.48 to 1.47 | 77% |
| 4A. Dual momentum + core | 0.90 | 0.36 to 1.47 | 83% |
| S&P 500 (SPY) | 0.74 | 0.19 to 1.38 | |
| 60/40 | 0.67 | 0.11 to 1.30 | 23% |

What this tells me:
- **Every range is wide**, about ±0.5. So 0.96 doesn't mean "about 1", it means "somewhere between 0.5 and 1.5".
- **Dual momentum beat SPY in 77% of the resampled runs** in the test, and in 83% over the whole 2008-2026 period. That's encouraging, but not proof.
- **Strategies that move together can be compared more precisely.** 1A and 1B hold mostly the same ETFs, so their noise cancels out, and 1A had the higher test Sharpe in 93% of runs. But in training it was the other way round. So the gap between them depends on the market period, not on luck within one period.
- **None of the ranges reach 2.0.** For a long-only, monthly ETF strategy with no leverage, a backtest Sharpe near 2 would make me suspect overfitting, not celebrate.

## Checking on older data (1992 to 2008)

8 years of test data can't prove much, and I'd looked at that period many times. So I ran strategy 1 with **unchanged rules** on 15 years that came before my data, using index funds as stand-ins for the ETFs (gold left out, it has no data that far back). I wrote the rules down before downloading anything. Details in the [strategy 1 README](strategies/dual_momentum/#checking-on-older-data-1992-to-2008).

![1A on older data](reports/dual_momentum/long_history.png)

| Nov 1992 to May 2008 | Sharpe | CAGR | Worst drop |
|---|---|---|---|
| **1. Dual momentum (no gold)** | **0.90** | **13.2%** | **-13.6%** |
| S&P 500 (VFINX) | 0.43 | 10.0% | -47.5% |
| 60/40 | 0.52 | 8.8% | -24.0% |

In the dot-com crash (2000 to 2002) it lost 1.9% while the S&P 500 lost 47.4%. The gap to the S&P 500 had a 95% bootstrap range of 0.01 to 0.92: just above zero, and the first time I can say the difference isn't luck at the 95% level.

## Checking on 100 years of US stocks

To get much more data without survivorship bias, I ran the strategy 1 rules on Ken French's 10 US industry portfolios, which are built from every listed stock at the time, dead companies included (monthly, 1927 to 2026). Rules written down and committed before running. Details in the [strategy 1 README](strategies/dual_momentum/#checking-on-100-years-of-us-stocks).

![100 years](reports/dual_momentum/century_check.png)

| Every 20 years | Sharpe, my rules | Sharpe, market |
|---|---|---|
| 1927-1946 | **0.42** | 0.28 |
| 1947-1966 | **1.09** | 0.90 |
| 1967-1986 | **0.43** | 0.23 |
| 1987-2006 | **0.63** | 0.48 |
| 2007-2026 | **0.69** | 0.64 |
| **Whole period** | **0.62** | 0.44 |

It won in every block, holding anywhere from 1 to 10 industries gave a similar Sharpe (0.61 to 0.66), and over 99 years the gap to the market had a 95% bootstrap range of 0.02 to 0.33. **So the edge is real, but modest:** about 0.2 of Sharpe, mostly from losing less in crashes.

## Why I built this

I joined a hackathon where we built an AI trading agent. My bot depended too much on AI for the strategy and the backtest, and it didn't work well in the end. So I wanted to learn backtesting myself and build something simple that I understand.

Each strategy folder has its own README with the method, how the settings were chosen, results and limitations.

## Dropped experiments

| Experiment | What I tried | Test Sharpe | Why I dropped it |
|---|---|---|---|
| [DAA (canary momentum)](strategies/daa/) | Two "canary" ETFs decide when to hide (Keller and Keuning, 2018) | 0.06 original, 0.41 with a better canary* | Its canaries only worked in some eras (BND failed once rates rose), and its 12-ETF basket lost to US stocks in both periods. Taking it apart showed no part works on my data |

\* The better canary was chosen after seeing the original's test, so it's not a clean test.

## How every strategy is tested

| Rule | What it means |
|---|---|
| **Same data** | Daily prices adjusted for dividends, from Yahoo Finance |
| **Same split** | Settings chosen on Jun 2008 to Dec 2018 only, then locked and tested on Jan 2019 to Dec 2026 |
| **Test run once** | Strategies 1, 1B, 2, 4A and 4B were tested once. Strategy 3's final version was not (see * above), and neither was the DAA fix (see Dropped experiments) |
| **No look-ahead** | Signals use month-end closes, trades happen on the next month's first trading day |
| **Same costs** | 0.1% on every dollar traded |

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
reports/bootstrap.py       90% ranges for every Sharpe ratio (block bootstrap)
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
```

## Notes

The idea comes from Gary Antonacci's dual momentum. I built the code and the testing myself while learning, with Claude as a tutor.

This is a learning project, not investment advice.
