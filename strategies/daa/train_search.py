"""DAA training search: top N (1-12) x breadth (1 or 2). Paper's setting: top 6, breadth 2."""
import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT))
sys.path.append(str(ROOT / "backtest"))
from config import COST, DAA_DATA_FILE
from metrics import daily_returns, cagr, sharpe, max_drawdown
from engine import run_backtest
from trade_dates import to_trade_dates
from strategies.daa.momentum_13612w import momentum_13612w
from strategies.daa.daa import daa_weights

TRAIN_START, TRAIN_END = "2008-06-02", "2018-12-31"   # same split as every strategy

prices = pd.read_csv(ROOT / DAA_DATA_FILE, index_col=0, parse_dates=True).loc["2007-05-30":]
month_starts = prices.groupby(prices.index.to_period("M")).head(1).index
mom = momentum_13612w(prices)
train = prices.loc[TRAIN_START:TRAIN_END]
bil = train["BIL"].pct_change()

rows = []
for breadth in (1, 2):
    for n in range(1, 13):
        w = to_trade_dates(daa_weights(mom, n, breadth), month_starts).loc[TRAIN_START:TRAIN_END]
        w = w.reindex(columns=prices.columns, fill_value=0.0)
        eq = run_backtest(train, w, cost=COST)
        rows.append({"breadth": breadth, "top N": n, "Sharpe": sharpe(daily_returns(eq).dropna(), bil),
                     "CAGR %": cagr(eq) * 100, "MaxDD %": max_drawdown(eq) * 100})

table = pd.DataFrame(rows).round(2)
print("DAA training period (0.1% cost, Sharpe over cash). Paper setting = breadth 2, top 6")
print("\nSharpe (rows = top N, columns = breadth):")
print(table.pivot(index="top N", columns="breadth", values="Sharpe").to_string())
print("\nMax drawdown %:")
print(table.pivot(index="top N", columns="breadth", values="MaxDD %").to_string())
print("\nCAGR %:")
print(table.pivot(index="top N", columns="breadth", values="CAGR %").to_string())
print("\nSame period: dual momentum Sharpe 0.64, MaxDD -14.11% | SPY 0.47, -50.70%")
