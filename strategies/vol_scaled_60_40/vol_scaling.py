# strategy 6: strategy 5 (60% stocks + momentum hedge) with volatility scaling on the stock part
import pandas as pd


def vol_scaled(weights, prices, target, days, stock="SPY", cash="BIL"):
    # cut the stock part when SPY is jumpy. scale = min(1, target / recent vol), the cut goes to cash.
    # weights are month-end weights from hedge_weights; vol is measured over the last `days` up to that month-end
    vol = prices[stock].pct_change(fill_method=None).rolling(days).std() * (252 ** 0.5)
    vol = vol.resample("ME").last().reindex(weights.index)
    scale = (target / vol).clip(upper=1.0)
    w = weights.copy()
    cut = w[stock] * (1 - scale)
    w[stock] = w[stock] - cut
    w[cash] = w[cash] + cut
    return w.dropna()
