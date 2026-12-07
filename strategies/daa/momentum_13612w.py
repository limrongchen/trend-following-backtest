"""13612W momentum (Keller & Keuning): recent months count more."""
import pandas as pd


def momentum_13612w(prices):
    """Daily prices -> month-end 13612W score for each ETF.
    score = (12*r1 + 4*r3 + 2*r6 + 1*r12) / 4, where rN = return over the past N months."""
    month_end = prices.resample("ME").last()
    r = {n: month_end / month_end.shift(n) - 1 for n in (1, 3, 6, 12)}
    return (12 * r[1] + 4 * r[3] + 2 * r[6] + 1 * r[12]) / 4
