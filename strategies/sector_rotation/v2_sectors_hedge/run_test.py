"""v2 test period: original sectors vs sectors + hedge.
NOTE: the test period was already seen by the v1 run, so this is NOT a clean out-of-sample test."""
import sys
from pathlib import Path
import pandas as pd
sys.path.append(str(Path(__file__).resolve().parents[3]))
from strategies.sector_rotation.common import load_data, momentum_weights
from config import COST, TEST_START, TOP_N, SECTOR_TOP_N, SECTOR_HEDGE_TOP_N
from metrics import report
from engine import run_backtest

prices, sectors, hedge, month_starts = load_data()
p = prices.loc[TEST_START:]
ms = month_starts[month_starts >= p.index[0]]
bil = p["BIL"].pct_change()

print(f"v2 TEST (already seen once, not fully out-of-sample)  (from {p.index[0].date()}, {COST:.1%} cost)")
report("v1 Sectors",    run_backtest(sectors.loc[TEST_START:], momentum_weights(sectors, SECTOR_TOP_N, month_starts).loc[TEST_START:], cost=COST), bil)
report("v2 Sec+hedge",  run_backtest(hedge.loc[TEST_START:], momentum_weights(hedge, SECTOR_HEDGE_TOP_N, month_starts).loc[TEST_START:], cost=COST), bil)
report("DualMom",       run_backtest(p, momentum_weights(prices, TOP_N, month_starts).loc[TEST_START:], cost=COST), bil)
report("SPY",           run_backtest(p[["SPY"]], pd.DataFrame({"SPY": 1.0}, index=ms)), bil)
report("60/40",         run_backtest(p[["SPY", "IEF"]], pd.DataFrame({"SPY": 0.6, "IEF": 0.4}, index=ms)), bil)
