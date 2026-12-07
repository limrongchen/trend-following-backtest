import pandas as pd


def momentum(prices, lookback_months):
    """
    Past N-month return of each ETF, measured at every month-end.
    Uses only month-end closes -> no look-ahead.
    """
    month_end = prices.resample("ME").last()     # last close of each month
    return month_end / month_end.shift(lookback_months) - 1


if __name__ == "__main__":
    prices = pd.read_csv("data/prices.csv", index_col=0, parse_dates=True)
    mom = momentum(prices.loc["2007-05-30":], 12)
    print(mom.loc["2008-10":"2008-12"].round(3))   # look at the crisis


