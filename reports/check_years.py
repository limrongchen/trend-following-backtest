
import pandas as pd

prices = pd.read_csv("data/prices.csv", index_col=0, parse_dates=True)

for year in [2008, 2022]:
    one_year = prices.loc[str(year)]

    first = prices.loc[str(year - 1)].iloc[-1]   # last price of the previous year
    last  = one_year.iloc[-1]
    ret = last / first - 1

    print(year)
    print((ret * 100).round(1))