# Trend-Following Backtest

A backtest framework for monthly ETF trend strategies, built while learning quant research. It has one engine and one set of metrics, and each strategy plugs into it, so they can be compared fairly.

![All strategies](reports/comparison/all_strategies.png)

## Why I built this

I joined a hackathon where we built an AI trading agent. My bot depended too much on AI for the strategy and the backtest, and it didn't work well in the end. So I wanted to learn backtesting myself and build something simple that I understand.

## Strategies

| Strategy | Idea | Test Sharpe | Test max drawdown |
|---|---|---|---|
| **[1. Dual momentum](strategies/dual_momentum/)** | Hold the 4 strongest ETFs; any weaker than cash goes to cash | **0.96** | -12.78% |
| **[2. Moving-average filter](strategies/ma_filter/)** | Each ETF holds its 1/7 seat only if above its 10-month average | 0.76 | **-7.06%** |
| **[3. Sector rotation](strategies/sector_rotation/)** | 9 US sectors plus TLT, IEF, GLD; hold the top 10, any weaker than cash goes to cash | 0.67* | -10.74% |
| **[4A. Dual momentum + core](strategies/core_satellite/)** | Fix the slow rebound: 50% of the money in a fixed 60/40 core that never leaves the market | 0.90 | -15.8% |
| **[4B. Sector rotation + core](strategies/core_satellite/)** | Same idea: 25% in a fixed core (40% stocks, 60% Treasuries) | 0.67 | -11.6% |
| S&P 500 (SPY) | Buy and hold | 0.74 | -33.72% |
| 60/40 | 60% SPY, 40% IEF | 0.67 | -21.18% |

Test period: Jan 2019 to Dec 2026. All numbers include a 0.1% cost on every trade. Sharpe is measured on returns above cash (BIL).

\* Strategy 3 was built in two steps. The first version (9 sectors only) scored 0.60 and -20.49% on the test. The final version was made after seeing that result, so its test is not fully out-of-sample.

## Key findings

- **Dual momentum:** best return for the risk taken (highest Sharpe).
- **MA filter:** smallest drops, but lowest return.
- **Sector rotation:** sectors alone lost to SPY. Adding bonds and gold halved the drawdown, but it still reacts slowly and misses rallies.
- **Core + satellite (4A, 4B):** a fixed core catches more of every rebound but loses more in every crash. Both versions were better in training and not in the test, so the slow rebound is a trade-off, not something I could fix.
- **What cuts the risk:** the strategy 3 tests showed that most of the protection comes from one rule: "if weaker than cash, go to cash". Picking the strongest assets added much less.

## Dropped experiments

| Experiment | What I tried | Test Sharpe | Why I dropped it |
|---|---|---|---|
| [DAA (canary momentum)](strategies/daa/) | Two "canary" ETFs decide when to hide (Keller and Keuning, 2018) | 0.06 original, 0.41 with a better canary* | Its canaries only worked in some eras (BND failed once rates rose), and its 12-ETF basket lost to US stocks in both periods. Taking it apart showed no part works on my data |

\* The better canary was chosen after seeing the original's test, so it's not a clean test.

Each strategy folder has its own README with the method, how the settings were chosen, results and limitations.

## How every strategy is tested

| Rule | What it means |
|---|---|
| **Same data** | Daily prices adjusted for dividends, from Yahoo Finance |
| **Same split** | Settings chosen on Jun 2008 to Dec 2018 only, then locked and tested on Jan 2019 to Dec 2026 |
| **Test run once** | Strategies 1 and 2 were tested once. Strategy 3's final version was not (see * above), and neither was the DAA fix (see Dropped experiments) |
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
```

The price data is not included in the repo. Run `data/download.py` first.

## Project structure

Shared parts (used by every strategy):

```
config.py                  settings: ETF list, locked strategy settings, trading cost
data/download.py           download daily adjusted prices from Yahoo Finance
backtest/engine.py         runs a portfolio day by day, with trading costs
backtest/metrics.py        CAGR, volatility, Sharpe, max drawdown
backtest/trade_dates.py    month-end signal -> trade on the next month's first day
backtest/run_benchmark.py  S&P 500 and 60/40
reports/plot_results.py    makes every chart, saved in one folder per strategy:
                           reports/dual_momentum/, ma_filter/, sector_rotation/, comparison/
reports/check_years.py     2008 and 2022 returns of each ETF
reports/strategy_summary.py  training vs test, yearly returns and key events for each strategy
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
