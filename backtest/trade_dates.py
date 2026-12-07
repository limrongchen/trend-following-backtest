import pandas as pd


def to_trade_dates(weights, month_starts):
    """Signal at month-end m -> traded on the first trading day of month m+1 (no look-ahead)."""
    w = weights.copy()
    w.index = w.index.to_period("M") + 1
    starts = pd.Series(month_starts, index=month_starts.to_period("M"))
    w = w[w.index.isin(starts.index)]
    w.index = pd.DatetimeIndex(starts[w.index].values)
    return w[w.sum(axis=1) > 0]
