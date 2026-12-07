# Trading Agent Backtest: Dual Momentum Strategy

Each month, this strategy picks the 4 ETFs with the best recent returns. If any of them is doing worse than cash (BIL), that part goes into BIL instead. The idea is dual momentum: follow the trend, but get out when things go down.

Goal: a better Sharpe ratio than the S&P 500 and a 60/40 portfolio, with a smaller biggest drop.

![Equity curve](reports/equity_curve.png)

## Why I built this

I joined a hackathon where we built an AI trading agent. My bot depended too much on AI for the strategy and the backtest, and it didn't work well in the end. So I wanted to learn backtesting myself and build something simple that I understand.

## Results

All numbers include a 0.1% cost on every trade. Sharpe is measured on returns above cash (BIL).

**Test period (Jan 2019 to Dec 2026).** I did not look at this data while choosing the settings, and I ran it only once.

| | CAGR | Volatility | Sharpe | Max drawdown |
|---|---|---|---|---|
| **Dual momentum** | 13.70% | 11.36% | **0.96** | **-12.78%** |
| S&P 500 (SPY) | 16.12% | 19.32% | 0.74 | -33.72% |
| 60/40 | 10.15% | 11.49% | 0.67 | -21.18% |

**Training period (Jun 2008 to Dec 2018).** This is the data I used to choose the settings.

| | CAGR | Volatility | Sharpe | Max drawdown |
|---|---|---|---|---|
| **Dual momentum** | 6.44% | 10.20% | 0.64 | **-14.11%** |
| S&P 500 (SPY) | 7.96% | 20.05% | 0.47 | -50.70% |
| 60/40 | 7.00% | 10.84% | 0.65 | -30.35% |

What I take from this: the strategy is mainly a safer plan, not a higher-return plan. It makes less than the S&P 500, but its biggest drop is much smaller in both periods.

Why it looks like this:

- **2008:** the strategy moved into Treasuries and gold, so it only fell about 10% while the S&P 500 fell about 50%.
- **2022:** stocks and bonds fell together. the strategy moved into commodities and cash, so it lost less than 60/40.
- **2014 to 2018:** in a steady bull market the strategy fell behind, and in the choppy 2015-16 market it had a drawdown of about 14%, worse than 60/40.
- In the training period its Sharpe is about the same as 60/40. The edge is mostly the smaller drawdown.

Later I want to use this plan as the base for an AI trading bot that follows these rules automatically.

## How it works

The asset pool has 8 ETFs: US stocks (SPY), US tech (QQQ), non-US stocks (EFA), long and medium Treasuries (TLT, IEF), gold (GLD), commodities (DBC) and cash (BIL).

At the end of every month:

1. **Score:** for each ETF, take the average of its 3, 6 and 12-month returns.
2. **Pick (relative momentum):** keep the 4 ETFs with the highest scores, 25% each.
3. **Check (absolute momentum):** if a picked ETF scores lower than cash (BIL), its 25% goes into BIL instead.
4. **Trade:** buy and sell on the first trading day of the next month, so the signal only uses prices that were already known.

The cash return works as the threshold: an ETF has to beat cash to be held. It changes with interest rates and is not a setting I tuned.

## How I tested it

I split the data into two parts:

- **Training (Jun 2008 to Dec 2018):** used to choose the settings.
- **Test (Jan 2019 to Dec 2026):** kept aside and run only once at the end.

If I used all the data to choose the settings, the results would look good only because the settings were fitted to that data (overfitting), and I would not know if the strategy really works.

What I did:

1. **First version:** 12-month momentum, top 3. It had a smaller drawdown than 60/40 but a lower Sharpe.
2. **Searched two settings on the training data:** the lookback (1, 3, 6, 9 or 12 months) and how many ETFs to hold (top 1 to 4). That is 20 combinations.
3. **What I found:** holding 3 or 4 ETFs was always better than 1 or 2. But the lookback was not stable. 6 months looked best, while 9 months was much worse, so the 6-month result might just be luck.
4. **Blended lookbacks:** to not depend on one lookback, I averaged several of them and tested 3 blends with top 2 to 4 (9 more tests, 29 in total).
5. **Chose 3 + 6 + 12 months, top 4.** It was not the highest score (3 + 6 + 9 + 12 had a Sharpe of 0.74 vs 0.70, before costs). But it sat in the middle of a group of good results. From stats, I didn't want to pick the top one, because it could be an outlier.
6. **Locked the settings** and wrote them down before running the test period once.

## Limitations

- **It lags in strong bull markets.** When stocks rise steadily, the strategy still holds some bonds, gold or cash, so it misses part of the gains. It fell behind the S&P 500 from about 2014 to 2018.
- **It struggles in choppy markets.** When trends keep reversing, it buys after a rise and sells after a fall. This caused its 2015-16 drawdown of about 14%.
- **It reacts late to very fast crashes.** The signal only updates once a month, so a crash that happens in a few weeks (like March 2020) hits it before it can move.
- **The test period was good for this kind of strategy.** the strategy was behind 60/40 for most of 2019 to 2024, and much of its lead came in the last two years. One test period is not proof, so I expect a Sharpe closer to the training result in the future.
- **Real trading is different from a backtest.** The backtest does not include taxes (for example, US withholding tax on ETF dividends for non-US investors), the USD exchange rate, or trading at prices slightly different from the close.

## How to run

Requires Python 3.10 or newer.

```bash
git clone https://github.com/limrongchen/dual-momentum-backtest.git
cd dual-momentum-backtest
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python3 data/download.py          # download prices into data/prices.csv
python3 backtest/run_benchmark.py # S&P 500 and 60/40 benchmarks
python3 backtest/param_search.py  # settings search on the training period
python3 backtest/run_test.py      # locked settings on the test period
python3 reports/plot_results.py   # save the equity curve chart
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
reports/plot_results.py    equity curve and drawdown chart
```

## Notes

The idea comes from Gary Antonacci's dual momentum. I built the code and the testing myself while learning, with Claude as a tutor.

This is a learning project, not investment advice.
