# DAA with the canary I picked on training (HYG + BND), test period, ran once.
# the other three are just for comparison, I decided that before running it
import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT))
sys.path.append(str(ROOT / "backtest"))
from config import COST, TEST_START, DAA_DATA_FILE, HAA_DATA_FILE, DAA_TOP_N, DAA_CANARY, DAA_CANARY_REFERENCE
from metrics import report
from engine import run_backtest
from trade_dates import to_trade_dates
from strategies.daa.momentum_13612w import momentum_13612w
from strategies.daa.daa import daa_weights

daa = pd.read_csv(ROOT / DAA_DATA_FILE, index_col=0, parse_dates=True)
tip = pd.read_csv(ROOT / HAA_DATA_FILE, index_col=0, parse_dates=True)[["TIP"]]
prices = daa.join(tip, how="left").loc["2007-05-30":]
month_starts = prices.groupby(prices.index.to_period("M")).head(1).index
mom = momentum_13612w(prices)
p = prices.loc[TEST_START:]
bil = p["BIL"].pct_change()


def run(canary):
    # breadth = number of canaries, so 1 bad = 50% defense, 2 bad = 100%
    w = daa_weights(mom, DAA_TOP_N, len(canary), canary=canary)
    w = to_trade_dates(w, month_starts).loc[TEST_START:]
    return run_backtest(p, w.reindex(columns=prices.columns, fill_value=0.0), cost=COST)


ms = month_starts[month_starts >= p.index[0]]
print(f"DAA CANARY TEST (run once!)  (from {p.index[0].date()}, {COST:.1%} cost, Sharpe over cash)")
report("MAIN HYG + BND", run(DAA_CANARY), bil)
for name, c in DAA_CANARY_REFERENCE.items():
    report(f"ref {name}", run(c), bil)
report("SPY", run_backtest(p[["SPY"]], pd.DataFrame({"SPY": 1.0}, index=ms)), bil)
report("60/40", run_backtest(p[["SPY", "IEF"]], pd.DataFrame({"SPY": 0.6, "IEF": 0.4}, index=ms)), bil)
