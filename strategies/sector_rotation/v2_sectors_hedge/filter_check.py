# which rule cuts the risk: picking winners, or going to cash?
# top 12 out of 12 = no picking at all, only "weaker than cash -> cash"
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[3]))
from strategies.sector_rotation.common import load_data, momentum_weights, holdings

prices, sectors, hedge, month_starts = load_data()
w12 = momentum_weights(hedge, 12, month_starts)

print("\n2008 crash: losers move to cash one by one")
for m in ["2008-07", "2008-10", "2008-12"]:
    holdings(w12, m)

print("\n2017 bull market: everything beats cash, so nothing is picked out")
holdings(w12, "2017-06")

# in training, holding all 12 with no cash rule had a -38.8% drawdown, top 12 with the rule had -10.2%.
# same assets, so the difference is the cash rule
