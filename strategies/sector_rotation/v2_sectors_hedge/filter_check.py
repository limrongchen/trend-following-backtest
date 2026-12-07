"""Which rule cuts the risk: picking winners (relative momentum) or going to cash (absolute momentum)?
Shows what top 12 (= no picking, only the cash filter) held in a crash and in a bull market."""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[3]))
from strategies.sector_rotation.common import load_data, momentum_weights, holdings

prices, sectors, hedge, month_starts = load_data()
w12 = momentum_weights(hedge, 12, month_starts)        # top 12 of 12 = keep everything that beats cash

for label, month in [("2008 crash: losers move to cash one by one", ["2008-07", "2008-10", "2008-12"]),
                     ("2017 bull market: everything beats cash, so nothing is picked out", ["2017-06"])]:
    print(f"\n{label}")
    for m in month:
        holdings(w12, m)
# Finding: "All 12, no filter" had a -38.8% drawdown in training; top 12 with the cash filter had -10.2%.
# Same assets, same diversification. The difference is the absolute momentum filter.
