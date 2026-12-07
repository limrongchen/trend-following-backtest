# Trend-Following Backtest

A backtest framework for monthly ETF trend strategies, built while learning quant research. It has one engine and one set of metrics, and each strategy plugs into it, so they can be compared fairly.

![All strategies](reports/all_strategies.png)

## Why I built this

I joined a hackathon where we built an AI trading agent. My bot depended too much on AI for the strategy and the backtest, and it didn't work well in the end. So I wanted to learn backtesting myself and build something simple that I understand.

## Strategies

| Strategy | Idea | Test Sharpe | Test max drawdown |
|---|---|---|---|
| **[1. Dual momentum](strategies/dual_momentum/)** | Hold the 4 strongest ETFs; any weaker than cash goes to cash | **0.96** | -12.78% |
| **[2. Moving-average filter](strategies/ma_filter/)** | Each ETF holds its 1/7 seat only if above its 10-month average | 0.76 | **-7.06%** |
| S&P 500 (SPY) | Buy and hold | 0.74 | -33.72% |
| 60/40 | 60% SPY, 40% IEF | 0.67 | -21.18% |

Test period Jan 2019 to Dec 2026, run once after the settings were locked. All numbers include a 0.1% cost on every trade, and Sharpe is measured on returns above cash (BIL).

In short: dual momentum gives the best return for the risk taken, and the MA filter gives the smallest drops. Each strategy folder has its own README with the method, how the settings were chosen, results and limitations.

## How every strategy is tested

- **Same data:** 8 ETFs (SPY, QQQ, EFA, TLT, IEF, GLD, DBC, BIL), daily prices adjusted for dividends.
- **Same split:** settings chosen on Jun 2008 to Dec 2018 only, then locked and tested once on Jan 2019 to Dec 2026.
- **No look-ahead:** signals use month-end closes and trades happen on the next month's first trading day.
- **Same costs:** 0.1% on every dollar traded.

## How to run

Requires Python 3.10 or newer.

```bash
git clone https://github.com/limrongchen/trend-following-backtest.git
cd trend-following-backtest
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python3 data/download.py          # download prices into data/prices.csv
python3 backtest/run_benchmark.py # S&P 500 and 60/40 benchmarks
python3 backtest/param_search.py  # settings search on the training period
python3 backtest/run_test.py      # locked settings on the test period
python3 reports/plot_results.py   # save all comparison charts

python3 strategies/ma_filter/ma_search.py    # strategy 2: settings search
python3 strategies/ma_filter/run_ma_test.py  # strategy 2: test period
```

The price data is not included in the repo. Run `data/download.py` first.

## Project structure

```
config.py                  settings: ETF list, locked strategy settings, trading cost
data/download.py           download daily adjusted prices from Yahoo Finance
signals/momentum.py        past N-month return of each ETF at each month-end
portfolio/dual_momentum.py blended momentum, top-N picks, cash check, trade dates
backtest/engine.py         runs a portfolio day by day, with trading costs
backtest/metrics.py        CAGR, volatility, Sharpe, max drawdown
backtest/run_benchmark.py  S&P 500 and 60/40
backtest/run_strategy.py   first version (12 months, top 3)
backtest/param_search.py   search over lookback and number of ETFs held
backtest/run_test.py       final test on 2019 to 2026
reports/check_years.py     2008 and 2022 returns of each ETF
reports/plot_results.py    equity curve and drawdown charts
strategies/dual_momentum/  README for strategy 1
strategies/ma_filter/      strategy 2 code and README
```

## Notes

The idea comes from Gary Antonacci's dual momentum. I built the code and the testing myself while learning, with Claude as a tutor.

This is a learning project, not investment advice.
