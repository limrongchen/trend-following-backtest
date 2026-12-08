import pandas as pd


def momentum_13612w(prices):
    # DAA's momentum score: (12*r1 + 4*r3 + 2*r6 + r12) / 4
    # r1 = last 1 month return etc. so the most recent month counts the most
    month_end = prices.resample("ME").last()
    r1 = month_end / month_end.shift(1) - 1
    r3 = month_end / month_end.shift(3) - 1
    r6 = month_end / month_end.shift(6) - 1
    r12 = month_end / month_end.shift(12) - 1
    return (12 * r1 + 4 * r3 + 2 * r6 + 1 * r12) / 4
