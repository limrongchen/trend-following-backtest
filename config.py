# all the settings in one place, so I don't have to dig through the code to change them

# main pool for strategies 1 and 2
TICKERS = {
    "SPY": "US large-cap stocks",
    "QQQ": "US tech stocks (Nasdaq-100)",
    "EFA": "Developed-market stocks outside the US",
    "TLT": "US Treasuries 20+ years",
    "IEF": "US Treasuries 7-10 years",
    "GLD": "Gold",
    "DBC": "Commodities basket",
    "BIL": "US T-bills 1-3 months (cash)",
}

START_DATE = "2000-01-01"      # download as far back as each ETF goes
DATA_FILE = "data/prices.csv"

# strategy 3: the 9 original sector ETFs + cash
SECTOR_TICKERS = {
    "XLK": "Technology",
    "XLF": "Financials",
    "XLE": "Energy",
    "XLV": "Health care",
    "XLY": "Consumer discretionary",
    "XLP": "Consumer staples",
    "XLI": "Industrials",
    "XLU": "Utilities",
    "XLB": "Materials",
    "BIL": "US T-bills 1-3 months (cash)",
}
SECTOR_DATA_FILE = "data/sector_prices.csv"

# DAA (dropped experiment)
DAA_TICKERS = {
    "SPY": "US large caps", "IWM": "US small caps", "QQQ": "US tech",
    "VGK": "European stocks", "EWJ": "Japanese stocks", "VWO": "Emerging-market stocks",
    "VNQ": "US real estate", "DBC": "Commodities", "GLD": "Gold",
    "TLT": "US Treasuries 20+ years", "HYG": "High-yield corporate bonds",
    "LQD": "Investment-grade corporate bonds", "BND": "US total bond market",
    "SHY": "US Treasuries 1-3 years", "IEF": "US Treasuries 7-10 years", "BIL": "US T-bills",
}
DAA_DATA_FILE = "data/daa_prices.csv"

# only used to get TIP (one of the canaries I tried for DAA)
HAA_TICKERS = {
    "SPY": "US large caps", "IWM": "US small caps", "VWO": "emerging markets",
    "VEA": "developed markets ex-US", "VNQ": "US real estate", "DBC": "commodities",
    "IEF": "7-10y Treasuries", "TLT": "20y+ Treasuries",
    "TIP": "inflation-protected Treasuries", "BIL": "1-3 month T-bills",
}
HAA_DATA_FILE = "data/haa_prices.csv"


# ---- settings below were picked on the training period (2008-06 to 2018-12) ----
# ---- and written down here before I ran the test period                      ----

TEST_START = "2019-01-01"
COST = 0.001              # 0.1% of every $ traded

# strategy 1: dual momentum
LOOKBACKS = (3, 6, 12)    # average of the 3, 6 and 12 month returns
TOP_N = 4                 # 3+6+12 / top 4 was in the middle of the good results, not the top one

# strategy 2: moving average filter
MA_MONTHS = 10            # Faber's setting, also the middle of 6-12
MA_METHOD = "slots"       # each ETF keeps a fixed 1/7 seat, empty seats go to cash

# strategy 3 v1: sectors only
SECTOR_TOP_N = 4          # top 3-5 were all similar, 4 is the middle

# strategy 3 v2: sectors + bonds and gold
# (made after seeing v1's test, so its test isn't fully clean)
SECTOR_HEDGE_ASSETS = ["TLT", "IEF", "GLD"]
SECTOR_HEDGE_TOP_N = 10   # top 8-12 were 0.69-0.71, way inside the noise, so I took the middle

# DAA (dropped)
DAA_TOP_N = 12            # my pick: hide when 1 canary is bad, hold all 12
DAA_BREADTH = 1
DAA_PAPER_TOP_N, DAA_PAPER_BREADTH = 6, 2      # the paper's setting, only for comparison

# DAA with a better canary (picked by canary_search.py on training)
DAA_CANARY = ["HYG", "BND"]
DAA_CANARY_REFERENCE = {"Original (VWO + BND)": ["VWO", "BND"], "HYG only": ["HYG"], "HYG + TIP": ["HYG", "TIP"]}

# strategy 4: core + satellite (picked by optimize_core.py on training)
CORE_SHARE = {"Dual momentum": 0.50, "Sector rotation": 0.25}    # how much money goes in the core
CORE_STOCKS = {"Dual momentum": 0.60, "Sector rotation": 0.40}   # how much of the core is SPY, rest is IEF

# strategy 1B: dual momentum, risk-weighted. same as 1, but the top 4 get money ~ 1 / their last
# 3 months of volatility instead of 25% each. picked on training before its test was run,
# but kept as a version AFTER seeing the test (it lost on Sharpe but lost less in 6 of 7 selloffs)
RISK_WEIGHT_VOL_DAYS = 63
