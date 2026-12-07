import pandas as pd

from strategies.dual_momentum.momentum import momentum


def dual_momentum_weights(mom, top_n, cash="BIL"):
    """
    mom   : momentum table (month-ends x ETFs)
    top_n : how many ETFs to hold
    return: weights table, same shape, each row sums to 1
    """
    weights = pd.DataFrame(0.0, index=mom.index, columns=mom.columns)

    for date, row in mom.iterrows():          # one month-end at a time
        row = row.dropna()                    # skip ETFs with no data yet
        if cash not in row:                   # cash return unknown -> can't decide
            continue

        top = row.nlargest(top_n)                 # 1) relative momentum: the N strongest
        for ticker, score in top.items():
            if score > row[cash]:             # 2) absolute momentum: beats cash?
                weights.loc[date, ticker] += 1 / top_n
            else:
                weights.loc[date, cash] += 1 / top_n

    return weights

def blended_momentum(prices, lookbacks=(3, 6, 12)):
    """Average of several lookback momentums -> less dependent on any single choice."""
    return sum(momentum(prices, lb) for lb in lookbacks) / len(lookbacks)