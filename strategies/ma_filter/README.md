# Strategy 2: Moving-Average Filter

Each month, every ETF is checked on its own: if its price is above its 10-month average, it keeps its seat. If not, that seat goes into cash (BIL). This is based on Meb Faber's trend-following paper (2007).

Goal: the smallest drops possible, even if it means making less money.

![MA filter vs benchmarks](../../reports/ma_filter/ma_vs_benchmarks.png)

## How it works

The pool is the same as dual momentum: SPY, QQQ, EFA, TLT, IEF, GLD, DBC, and cash (BIL).

At the end of every month:

1. **Check:** for each of the 7 non-cash ETFs, is the price above its 10-month average?
2. **Seats:** each of the 7 ETFs has a fixed seat of 1/7.
3. **Fill:** if an ETF is above its average, it fills its seat. If not, its seat goes into BIL.
4. **Trade:** on the first trading day of the next month.

So if only 3 ETFs are above their average, the portfolio is 3/7 invested and 4/7 in cash. There is no ranking and no "top N". The market decides how many are held.

Example: closes of 100, 102, 105, 103, 108, 110, 107, 112, 115, 98 give an average of 106. The latest close is 98, below 106, so that ETF goes to cash.

## How I chose the settings

Same rules as dual momentum: settings were chosen on the training period (Jun 2008 to Dec 2018) only, then locked before running the test period once.

I tested 4 average lengths (6, 8, 10 and 12 months) and 2 ways to split the money:

- **Method 1 (equal):** split the money equally among the ETFs above their average.
- **Method 2 (seats):** each ETF has a fixed 1/7 seat, and empty seats go to cash.

What I found:

- Method 2 was better in every row: higher Sharpe and about half the drawdown (around -10% vs -20%). Method 1 puts everything into a few ETFs when most are falling.
- The average length did not matter much (Sharpe 0.48 to 0.56). No cliff, so the result is not luck.
- I chose **10 months, Method 2**. It is Faber's original setting and sits in the middle of the stable range. 6 months was a bit higher but at the edge of what I tested.

## Results

All numbers include a 0.1% cost on every trade. Sharpe is measured on returns above cash (BIL).

**Test period (Jan 2019 to Dec 2026), run once:**

| | CAGR | Volatility | Sharpe | Max drawdown |
|---|---|---|---|---|
| **MA filter** | 8.10% | **7.20%** | 0.76 | **-7.06%** |
| Dual momentum | 13.70% | 11.36% | **0.96** | -12.78% |
| S&P 500 (SPY) | 16.12% | 19.32% | 0.74 | -33.72% |
| 60/40 | 10.15% | 11.49% | 0.67 | -21.18% |

**Training period (Jun 2008 to Dec 2018):** Sharpe 0.48, CAGR 3.3%, max drawdown -9.2%.

What I take from this:

- It had the smallest drawdown and lowest volatility of all four.
- Its Sharpe was better than SPY and 60/40, but lower than dual momentum.
- Its return doubled from training to test. From 2023, cash paid about 4 to 5%, so the cash seats were earning money. From 2009 to 2015 cash paid almost nothing.

## Compared with dual momentum

![MA filter vs dual momentum](../../reports/ma_filter/ma_vs_dualmom.png)

- Dual momentum always keeps 4 seats invested in the strongest ETFs, so it makes more.
- The MA filter often holds a lot of cash, so it makes less but falls less.
- Both strategies picked Treasuries and gold and dropped all stock ETFs at the end of 2008, using completely different rules. That makes me trust the trend idea more.

## Limitations

- **Low return when cash pays nothing.** In 2009 to 2015 it made only about 3 to 4% a year.
- **Lags strong bull markets** even more than dual momentum, because some seats sit in cash.
- **One test period** that included high cash rates, which helped this strategy.

## Files

```
strategies/ma_filter/moving_average.py  is each ETF above its N-month average?
strategies/ma_filter/ma_filter.py       turn the signal into weights (Method 1 or 2)
strategies/ma_filter/ma_search.py       search on the training period
strategies/ma_filter/run_ma_test.py     locked settings on the test period
```

Run from the project folder:

```bash
python3 strategies/ma_filter/ma_search.py
python3 strategies/ma_filter/run_ma_test.py
```
