"""Project-wide settings. Change things here, not inside the code."""

# Asset pool (资产池) — see Learning Log, Lesson 3
TICKERS = {
    "SPY": "US large-cap stocks",
    "QQQ": "US tech stocks (Nasdaq-100)",
    "EFA": "Developed-market stocks outside the US",
    "TLT": "US Treasuries 20+ years (long duration)",
    "IEF": "US Treasuries 7-10 years (medium duration)",
    "GLD": "Gold",
    "DBC": "Commodities basket",
    "BIL": "US T-bills 1-3 months (cash proxy)",
}

START_DATE = "2000-01-01"          # download as far back as each ETF exists
DATA_FILE = "data/prices.csv"      # where the cleaned prices are saved


# --- v2 strategy: LOCKED on 2026-12-06 after the training-period search (2008-06 to 2018-12) ---
LOOKBACKS = (3, 6, 12)    # blended momentum: average of 3, 6 and 12-month returns
TOP_N = 4                 # hold the 4 strongest ETFs
TEST_START = "2019-01-01" # out-of-sample test period starts here

COST = 0.001              # 0.1% per $ traded (spread + commission, conservative)
# --- Moving-average filter: LOCKED on 2026-12-07 after the training-period search (2008-06 to 2018-12) ---
MA_MONTHS = 10            # price vs its 10-month average (Faber's original setting, middle of a stable range)
MA_METHOD = "slots"       # each of the 7 risky ETFs has a fixed 1/7 seat; empty seats go to cash
