import pandas as pd


def run_backtest(prices, weights, start_value=100.0, cost=0.0):
    """
    prices : daily prices, one column per ETF
    weights: target weights, one row per rebalance date (each row sums to 1)
    returns: equity curve = portfolio value every day
    """
    returns = prices.pct_change().fillna(0)   # day 1 has no return -> treat as 0
    holdings = None                           # $ in each ETF (None = not invested yet)
    values = []

    for date in prices.index:                 # walk through history one day at a time
        if holdings is not None:
            # each position grows by its OWN return that day
            holdings = holdings * (1 + returns.loc[date])
            value = holdings.sum()           # portfolio value = sum of all positions
        else:
            value = start_value

        if date in weights.index:                       # rebalance day
            target = value * weights.loc[date]          # $ we want in each ETF
            if holdings is not None:
                traded = (target - holdings).abs().sum()   # $ bought + $ sold (turnover)
                value -= traded * cost                  # pay the trading cost
                target = value * weights.loc[date]      # re-split what's left after fees
            holdings = target

        values.append(value)

    return pd.Series(values, index=prices.index)