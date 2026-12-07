"""v1 test period, run once: locked top 4 sectors vs earlier strategies and benchmarks."""
import sys
from pathlib import Path
import pandas as pd
sys.path.append(str(Path(__file__).resolve().parents[3]))
from strategies.sector_rotation.common import load_data, momentum_weights
from config import COST, TEST_START, LOOKBACKS, TOP_N, MA_MONTHS, MA_METHOD, SECTOR_TOP_N
from metrics import report
from engine import run_backtest
from trade_dates import to_trade_dates
from strategies.ma_filter.moving_average import above_moving_average
from strategies.ma_filter.ma_filter import ma_filter_weights

prices, sectors, hedge, month_starts = load_data()
w_sec = momentum_weights(sectors, SECTOR_TOP_N, month_starts)
w_dm  = momentum_weights(prices, TOP_N, month_starts)
w_ma  = to_trade_dates(ma_filter_weights(above_moving_average(prices, MA_MONTHS), method=MA_METHOD), month_starts)

p = prices.loc[TEST_START:]
ms = month_starts[month_starts >= p.index[0]]
bil = p["BIL"].pct_change()

print(f"v1 OUT-OF-SAMPLE TEST (run once!)  (from {p.index[0].date()}, {COST:.1%} cost, Sharpe over cash)")
report("Sectors",   run_backtest(sectors.loc[TEST_START:], w_sec.loc[TEST_START:], cost=COST), bil)
report("DualMom",   run_backtest(p, w_dm.loc[TEST_START:], cost=COST), bil)
report("MA filter", run_backtest(p, w_ma.loc[TEST_START:], cost=COST), bil)
report("SPY",       run_backtest(p[["SPY"]], pd.DataFrame({"SPY": 1.0}, index=ms)), bil)
report("60/40",     run_backtest(p[["SPY", "IEF"]], pd.DataFrame({"SPY": 0.6, "IEF": 0.4}, index=ms)), bil)
