# v1: only the 9 sectors + cash. try holding the top 1 to 5 (training only)
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[3]))
from strategies.sector_rotation.common import load_data, momentum_weights, TRAIN_START, TRAIN_END
from config import COST
from metrics import report
from engine import run_backtest

prices, sectors, hedge, month_starts = load_data()
train = sectors.loc[TRAIN_START:TRAIN_END]
bil = train["BIL"].pct_change()

print("v1 SECTORS ONLY, training period (0.1% cost, Sharpe over cash)")
for n in [1, 2, 3, 4, 5]:
    w = momentum_weights(sectors, n, month_starts).loc[TRAIN_START:TRAIN_END]
    report(f"top {n}", run_backtest(train, w, cost=COST), bil)

# top 3, 4, 5 were all close (0.45 / 0.50 / 0.48), so I took 4, the middle one
