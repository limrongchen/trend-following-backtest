# 1C: dual momentum with a beta control. long the strategy, short SPY so the whole thing has a chosen beta.
# beta 1 = moves like the market, beta 0 = market neutral (only the picking skill is left)
import pandas as pd


def beta_controlled(weights, prices, target, days=63, market="SPY", cash="BIL"):
    # weights: month-end weights of the strategy. for each month-end, the beta of THAT portfolio
    # is estimated from the last `days` of daily returns (only data up to that day)
    daily = prices.pct_change(fill_method=None)
    out = {}
    for date, w in weights.iterrows():
        past = daily.loc[:date].tail(days)
        if len(past) < days:
            continue
        held = w[w != 0].index
        port = (past[held] * w[held]).sum(axis=1)
        beta = port.cov(past[market]) / past[market].var()
        new = w.copy()
        short = target - beta              # negative = short SPY
        new[market] = new.get(market, 0.0) + short
        new[cash] = new.get(cash, 0.0) - short
        out[date] = new
    return pd.DataFrame(out).T
