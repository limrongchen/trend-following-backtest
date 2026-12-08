# v1 lost to SPY in the test, so I looked at what it actually held.
# this runs on the test period AFTER the test, only to explain it. nothing gets changed.
import sys
from pathlib import Path
import pandas as pd
sys.path.append(str(Path(__file__).resolve().parents[3]))
from strategies.sector_rotation.common import load_data, momentum_weights, holdings
from config import COST, TEST_START, TOP_N, SECTOR_TOP_N
from engine import run_backtest

prices, sectors, hedge, month_starts = load_data()
w_sec = momentum_weights(sectors, SECTOR_TOP_N, month_starts)
w_dm = momentum_weights(prices, TOP_N, month_starts)

# 1. return each year (2019 starts from $100)
eq = pd.DataFrame({
    "Sectors": run_backtest(sectors.loc[TEST_START:], w_sec.loc[TEST_START:], cost=COST),
    "DualMom": run_backtest(prices.loc[TEST_START:], w_dm.loc[TEST_START:], cost=COST),
})
year_end = eq.resample("YE").last()
year_end.loc[pd.Timestamp("2018-12-31")] = 100.0
year_end["SPY"] = prices["SPY"].resample("YE").last()
yearly = year_end.sort_index().pct_change().dropna() * 100
yearly.index = yearly.index.year
print("1. Yearly returns (%)")
print(yearly.round(1).to_string())

# 2. 2022 was the inflation year. did it find the sectors that held up?
print("\n2. Holdings in 2022")
holdings(w_sec, "2022")

# 3. 2023 was the AI rally. how fast did it switch into tech?
print("\n3. Holdings Dec 2022 to Jan 2024")
holdings(w_sec, slice("2022-12", "2024-01"))
y = sectors.loc["2022-12-30":"2023-12-29"]
print("\n4. Sector returns in 2023 (%)")
print(((y.iloc[-1] / y.iloc[0] - 1) * 100).round(1).sort_values(ascending=False).to_string())

# what I found: it kept XLE for 7 months of 2023 (XLE did -0.6%) because 2022 still made it look strong,
# and only bought XLK (+56%) in April. momentum looks backwards so it's late when the trend turns
