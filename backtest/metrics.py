import pandas as pd
import numpy as np 

TRADING_DAYS = 252   # almost 252 trading days in a year


def daily_returns(prices):
    return prices.pct_change()   # find the change in prices and divide by yesterday's price


def cagr(equity):   #Compound Annual Growth Rate
    total_growth = equity.iloc[-1] / equity.iloc[0]   
    years = len(equity) / TRADING_DAYS                
    return total_growth ** (1 / years) - 1             # total growth per year, minus 1 to get the growth rate (cagr)

def volatility(returns):
    """daily returns -> annualised volatility"""
    return returns.std() * np.sqrt(TRADING_DAYS)


def sharpe(returns, rf=0.0):
    annual_return = returns.mean() * TRADING_DAYS
    return (annual_return - rf) / volatility(returns)


def max_drawdown(equity):
    """equity curve -> worst peak-to-trough fall (a negative number)"""
    peak = equity.cummax()              # highest value so far
    drawdown = equity / peak - 1       # how far below the peak each day
    return drawdown.min()             # the worst day

def report(name, equity, rf_returns=None):
    r = daily_returns(equity).dropna()
    print(f"{name:8s} | End ${equity.iloc[-1]:7.2f} | CAGR {cagr(equity):6.2%} | "
          f"Vol {volatility(r):6.2%} | Sharpe {sharpe(r, rf_returns):.2f} | MaxDD {max_drawdown(equity):.2%}")
    
def sharpe(returns, rf_returns=None):
    """annualised Sharpe. rf_returns = daily returns of cash (BIL); None -> rf = 0"""
    if rf_returns is not None:
        returns = returns - rf_returns.reindex(returns.index).fillna(0)   # excess return over cash
    return returns.mean() * TRADING_DAYS / volatility(returns)
