import pandas as pd
from metrics import daily_returns, cagr, volatility, sharpe, max_drawdown, report
from engine import run_backtest



# 1. take the spy prices 
prices = pd.read_csv("data/prices.csv", index_col=0, parse_dates=True)
spy = prices["SPY"].loc["2007-05-30":]

# 2. imagine invest 100 at the start
equity = spy / spy.iloc[0] * 100

# 3. call the tools
print(f"Start: ${equity.iloc[0]:.2f}  ->  End: ${equity.iloc[-1]:.2f}")
print(f"SPY CAGR: {cagr(equity):.2%}")


# volatility, sharpe, max_drawdown
returns = daily_returns(spy)
print(f"Volatility: {volatility(returns):.2%}")
print(f"Sharpe:     {sharpe(returns):.2f}")
print(f"Max DD:     {max_drawdown(equity):.2%}")




# test if i using rebalancing method


# 1. load prices from the backtest start date
prices = pd.read_csv("data/prices.csv", index_col=0, parse_dates=True)
prices = prices.loc["2007-05-30":]

# 2. rebalance dates = first trading day of every month
month_starts = prices.groupby(prices.index.to_period("M")).head(1).index

# 3. benchmark A: 100% SPY
w_spy = pd.DataFrame({"SPY": 1.0}, index=month_starts)
eq_spy = run_backtest(prices[["SPY"]], w_spy)

# 4. benchmark B: 60% SPY / 40% IEF, rebalanced monthly
w_6040 = pd.DataFrame({"SPY": 0.6, "IEF": 0.4}, index=month_starts)
eq_6040 = run_backtest(prices[["SPY", "IEF"]], w_6040)

report("SPY", eq_spy)
report("60/40", eq_6040)



