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
DATA_END = "2026-09-30"        # every data set stops here, the last month of Ken French's data,
                               # so the ETF strategies and the stock data cover exactly the same test years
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

# ---- long history check: strategy 1A on years BEFORE my data (never looked at) ----
# rules locked before downloading anything:
#   1A unchanged: 3/6/12 blend, top 4, weaker than cash -> cash, 0.1% cost
#   each ETF is replaced by the index fund (or index) that tracks the same market and goes back furthest
#   if nothing goes back to 1991, that asset is left out (the pool gets smaller, top 4 stays)
#   period: from the first month every proxy has 12 months of history, to May 2008 (my training starts Jun 2008)
LONG_CANDIDATES = {
    "SPY": ["VFINX", "^GSPC"],            # Vanguard 500 Index fund / S&P 500 index (price only)
    "QQQ": ["RYOCX", "^NDX"],             # Rydex Nasdaq-100 fund / Nasdaq-100 index (price only)
    "EFA": ["VEURX", "VPACX"],            # Vanguard Europe + Vanguard Pacific index funds, 50/50 = developed ex-US
    "TLT": ["VUSTX"],                     # Vanguard Long-Term Treasury fund
    "IEF": ["VFITX"],                     # Vanguard Intermediate-Term Treasury fund
    "GLD": ["GC=F"],                      # gold futures (probably too short, then gold is left out)
    "DBC": ["^SPGSCI"],                   # S&P GSCI commodity index (if Yahoo has it)
    "BIL": ["^IRX"],                      # 13-week T-bill yield, turned into a daily return
}
LONG_DATA_FILE = "data/long_prices.csv"

# ---- 100-year check: my rules on Ken French's industry portfolios (built from ALL US stocks, dead ones too) ----
# locked before downloading anything:
#   10 industry portfolios, value-weighted, monthly returns (closest to the 9 sector ETFs of strategy 3)
#   strategy 1A rules unchanged: 3/6/12 blend, top 4, weaker than cash -> cash (cash = French's risk-free rate)
#   0.1% cost on every $ traded. compared with the whole US market (Mkt-RF + RF) and a 60/40-free market check
#   whole period reported, plus every 20-year block, so I can see if it works in every era
#   also locked: top 1 to 10 all shown (only to see if the result depends on N, NOT to pick one)
#   and a proper split inside the 100 years: pick N on 1927-1975 (middle of the plateau), test once on 1976-2026
FRENCH_INDUSTRY_FILE = "data/french_10_industries.csv"
FRENCH_FACTORS_FILE = "data/french_factors.csv"

# ---- strategy 5: 60/40 with a hedge that adapts ----
# 60% SPY always (same as the 60/40 benchmark). the 40% goes to the best hedges by the 3/6/12 blend
# (from strategy 1); a pick that doesn't beat cash goes to cash.
# HEDGE_PICKS was chosen on training 2008-2018 by train_search.py: top 1-4 were all 0.51-0.55,
# so the middle (top 2). H2 = same but picks the lowest correlation to SPY over 3 months (also tried)
HEDGE_STOCK_SHARE = 0.6
HEDGE_ASSETS = ["TLT", "IEF", "GLD", "DBC"]
HEDGE_PICKS = 2
HEDGE_CORR_DAYS = 63

# ---- strategy 6: strategy 5 + volatility scaling on the stock part (locked before running anything) ----
# stock share = 60% x min(1, target vol / SPY's recent vol), the cut goes to cash, never above 60% (no leverage).
# the 40% hedge part is unchanged. checked monthly like everything else.
# grid on training 2008-2018: target 10/12/15/18/20% x lookback 21/63 days.
# pick: middle of the Sharpe plateau (within 0.05 of best). only go to the test if it beats plain strategy 5 on training
# risk limit, same as I used before: training max drawdown no worse than -25% (half of SPY's -50.7%)
RISK_MAX_DD = -25.0
VOL_TARGETS = [0.10, 0.12, 0.15, 0.18, 0.20]
VOL_WINDOWS = [21, 63]
# picked on training: the 21-day row was best at every target, its middle target is 15% (Sharpe 0.66)
VOL_TARGET = 0.15
VOL_DAYS = 21

# ---- 1C: strategy 1 with a beta control (locked before running anything) ----
# each month-end: estimate the beta to SPY of the portfolio I'm about to hold (today's weights, last 63 days of
# prices, so no look-ahead), then short SPY to bring it to the target. short proceeds sit in cash (BIL).
# grid on training 2008-2018: target beta 0 / 0.25 / 0.5. pick the middle of the plateau,
# and only go to the test if it beats plain 1A's training Sharpe
BETA_TARGETS = [0.0, 0.25, 0.5]
BETA_DAYS = 63

# ---- strategy 7: stock momentum long/short on 100 years (locked before downloading) ----
# Ken French's 10 portfolios formed on prior 2-12 month return, value-weighted, monthly, built from every
# NYSE/AMEX/NASDAQ stock at the time (dead ones too). French's sorts, nothing changed by me.
#   L/S: long the top decile (winners), short the bottom decile (losers), every month
#   L/S + volatility scaling: scale = min(1, target / recent vol of the L/S), the rest in cash.
#     grid on training 1927-1975: target 10/12/15/20% x vol over the last 6 / 12 months.
#     pick the middle of the Sharpe plateau, only test if it beats plain L/S in training. test 1976-2026 once
#   French's returns have no trading costs, and stock momentum trades a lot, so results are before costs
FRENCH_MOM_FILE = "data/french_momentum_deciles.csv"
MOM_VOL_TARGETS = [0.10, 0.12, 0.15, 0.20]
MOM_VOL_MONTHS = [6, 12]

# ---- proof checks for every strategy (locked before running any of them) ----
# every strategy's own locked rules, unchanged, on two extra data sets:
#   A. Nov 1992 - May 2008, stand-in funds (see LONG_CANDIDATES). no gold, so gold is just left out of every pool.
#      sector ETFs didn't exist yet, so Ken French's 10 daily industry portfolios stand in for the 9 sectors.
#      cash = 13-week T-bill. compared with the S&P 500 (VFINX) and 60/40 (VFINX / VFITX).
#   B. 1927 - Sep 2026, Ken French's 10 industries (stocks only) + the risk-free rate as cash.
#      only for strategies that need nothing but stocks and cash: 1, 1B, 2, 3 v1 (= strategy 1's rules on sectors).
#      3 v2, 4A, 4B, 5 and 6 need bonds, gold or commodities, and there's no free data for those back to 1927.
#      1B's volatility comes from French's DAILY industry returns (same 63-day window as with ETFs).
#   strategy 7 is already on 1927-2026 stock data; for A it's just its own returns over the same months.
# a strategy "passes" a check if its Sharpe beats the S&P 500 (A) or the market (B)
FRENCH_INDUSTRY_DAILY_FILE = "data/french_10_industries_daily.csv"
