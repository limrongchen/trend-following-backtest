"""v1 training search: hold the top N of the 9 sectors (losers vs BIL go to cash)."""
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
# Result: top 3-5 is a plateau (0.45 / 0.50 / 0.48), so top 4 (the middle) was locked.
