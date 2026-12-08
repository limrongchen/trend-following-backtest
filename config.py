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

# Strategy 3 universe: the 9 original US sector ETFs (all start in Dec 1998) + cash
SECTOR_TICKERS = {
    "XLK": "Technology",
    "XLF": "Financials",
    "XLE": "Energy",
    "XLV": "Health care",
    "XLY": "Consumer discretionary (cars, retail, travel)",
    "XLP": "Consumer staples (food, household goods)",
    "XLI": "Industrials",
    "XLU": "Utilities",
    "XLB": "Materials",
    "BIL": "US T-bills 1-3 months (cash proxy)",
}
SECTOR_DATA_FILE = "data/sector_prices.csv"

# Strategy 4 universe: Keller's Defensive Asset Allocation (DAA), global version
DAA_TICKERS = {
    "SPY": "US large caps", "IWM": "US small caps", "QQQ": "US tech",
    "VGK": "European stocks", "EWJ": "Japanese stocks", "VWO": "Emerging-market stocks",
    "VNQ": "US real estate", "DBC": "Commodities", "GLD": "Gold",
    "TLT": "US Treasuries 20+ years", "HYG": "High-yield corporate bonds", "LQD": "Investment-grade corporate bonds",
    "BND": "US total bond market (canary)",
    "SHY": "US Treasuries 1-3 years (cash)", "IEF": "US Treasuries 7-10 years (cash)", "BIL": "US T-bills (cash)",
}
DAA_DATA_FILE = "data/daa_prices.csv"

# HAA universe (Keller & Keuning 2023, "Hybrid Asset Allocation"): TIP is the only canary
HAA_TICKERS = {
    "SPY": "US large caps", "IWM": "US small caps", "VWO": "emerging markets", "VEA": "developed markets ex-US",
    "VNQ": "US real estate", "DBC": "commodities", "IEF": "7-10y Treasuries", "TLT": "20y+ Treasuries",
    "TIP": "inflation-protected Treasuries (canary)", "BIL": "1-3 month T-bills (cash)",
}
HAA_DATA_FILE = "data/haa_prices.csv"


# --- v2 strategy: LOCKED on 2026-12-06 after the training-period search (2008-06 to 2018-12) ---
LOOKBACKS = (3, 6, 12)    # blended momentum: average of 3, 6 and 12-month returns
TOP_N = 4                 # hold the 4 strongest ETFs
TEST_START = "2019-01-01" # out-of-sample test period starts here

COST = 0.001              # 0.1% per $ traded (spread + commission, conservative)
# --- Moving-average filter: LOCKED on 2026-12-07 after the training-period search (2008-06 to 2018-12) ---
MA_MONTHS = 10            # price vs its 10-month average (Faber's original setting, middle of a stable range)
MA_METHOD = "slots"       # each of the 7 risky ETFs has a fixed 1/7 seat; empty seats go to cash

# --- Sector rotation: LOCKED on 2026-12-07 after the training-period search (2008-06 to 2018-12) ---
SECTOR_TOP_N = 4          # hold the 4 strongest sectors (top 3-5 was a stable range; 4 is the middle)
                          # momentum blend reused from strategy 1 (LOOKBACKS), not searched again

# --- Sector + hedge (improved sector rotation): LOCKED on 2026-12-07 after the training-period search ---
# NOTE: the test period was already seen once (by the plain sector run), so its test is not fully out-of-sample.
SECTOR_HEDGE_ASSETS = ["TLT", "IEF", "GLD"]   # added to the 9 sectors + BIL
SECTOR_HEDGE_TOP_N = 10   # top 8-12 all had Sharpe 0.69-0.71 (inside noise, SE ~0.34); 10 is the middle

# --- DAA (Keller & Keuning 2018): LOCKED on 2026-12-07 after the training-period search, BEFORE any test run ---
DAA_TOP_N   = 12   # main pick: breadth 1, top 11-12 were within 0.05 of the best Sharpe; 12 = middle by the plateau rule
DAA_BREADTH = 1    # one bad canary (VWO or BND) -> 100% defensive. Breadth 1 beat breadth 2 in all 12 rows
DAA_PAPER_TOP_N, DAA_PAPER_BREADTH = 6, 2   # the paper's own setting, kept as a reference (declared before the test)

# --- DAA canary choice: LOCKED on 2026-12-07 by canary_search.py (training only), BEFORE the test run ---
# Rule: highest Sharpe in the WORSE half of training (2008-13 vs 2014-18); ties within 0.05 -> fewer alarms.
DAA_CANARY = ["HYG", "BND"]            # 1 bad = 50% defense, 2 bad = 100%. Worse-half Sharpe 0.82, alarms 41% of months
DAA_CANARY_REFERENCE = {"Original (VWO + BND)": ["VWO", "BND"], "HYG only": ["HYG"], "HYG + TIP": ["HYG", "TIP"]}

# --- Strategy 5, core + satellite: LOCKED on 2026-12-08 by optimize_core.py (training only), before the test ---
# Objective: max training Sharpe. Constraints (locked before computing): upside capture >= 50%, downside capture <= 50%.
CORE_SHARE = {"Dual momentum": 0.50, "Sector rotation": 0.25}    # share of money in the core
CORE_STOCKS = {"Dual momentum": 0.60, "Sector rotation": 0.40}   # stocks (SPY) inside the core, rest in IEF
