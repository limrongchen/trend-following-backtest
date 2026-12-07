import pandas as pd


def above_moving_average(prices, months=10):
    """
    At each month-end: is each ETF's price above its N-month average?
    Returns a True/False table (month-ends x ETFs).
    """
    month_end = prices.resample("ME").last()          # same as momentum.py
    ma = month_end.rolling(months).mean()                 # N-month moving average
    return month_end > ma


if __name__ == "__main__":
    prices = pd.read_csv("data/prices.csv", index_col=0, parse_dates=True)
    sig = above_moving_average(prices.loc["2007-05-30":], 10)
    print(sig.loc["2008-08":"2009-01"])     # what did it say during the 2008 crisis?
