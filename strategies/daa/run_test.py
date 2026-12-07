"""DAA test period, run once. B (our pick) is the main strategy, A (paper) is the reference. Both locked first."""
import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT))
sys.path.append(str(ROOT / "backtest"))
from config import (COST, TEST_START, LOOKBACKS, TOP_N, DATA_FILE, DAA_DATA_FILE,
                    DAA_TOP_N, DAA_BREADTH, DAA_PAPER_TOP_N, DAA_PAPER_BREADTH)
from metrics import report
from engine import run_backtest
from trade_dates import to_trade_dates
from strategies.daa.momentum_13612w import momentum_13612w
from strategies.daa.daa import daa_weights
from strategies.dual_momentum.dual_momentum import dual_momentum_weights, blended_momentum

daa = pd.read_csv(ROOT / DAA_DATA_FILE, index_col=0, parse_dates=True).loc["2007-05-30":]
prices = pd.read_csv(ROOT / DATA_FILE, index_col=0, parse_dates=True).loc["2007-05-30":]
month_starts = prices.groupby(prices.index.to_period("M")).head(1).index
mom = momentum_13612w(daa)


def daa_run(top_n, breadth):
    w = to_trade_dates(daa_weights(mom, top_n, breadth), month_starts).loc[TEST_START:]
    return run_backtest(daa.loc[TEST_START:], w.reindex(columns=daa.columns, fill_value=0.0), cost=COST)


p = prices.loc[TEST_START:]
ms = month_starts[month_starts >= p.index[0]]
bil = p["BIL"].pct_change()
w_dm = to_trade_dates(dual_momentum_weights(blended_momentum(prices, LOOKBACKS), TOP_N), month_starts)

print(f"DAA OUT-OF-SAMPLE TEST (run once!)  (from {p.index[0].date()}, {COST:.1%} cost, Sharpe over cash)")
report("DAA B (ours)",  daa_run(DAA_TOP_N, DAA_BREADTH), bil)
report("DAA A (paper)", daa_run(DAA_PAPER_TOP_N, DAA_PAPER_BREADTH), bil)
report("DualMom",       run_backtest(p, w_dm.loc[TEST_START:], cost=COST), bil)
report("SPY",           run_backtest(p[["SPY"]], pd.DataFrame({"SPY": 1.0}, index=ms)), bil)
report("60/40",         run_backtest(p[["SPY", "IEF"]], pd.DataFrame({"SPY": 0.6, "IEF": 0.4}, index=ms)), bil)
