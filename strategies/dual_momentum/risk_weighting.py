# strategy 1B: dual momentum with risk in it. same pool, same top 4, same 3/6/12 blend, same cash rule.
# two ideas I tried on training:
#   rank by return / volatility instead of return (risk-adjusted momentum, Dudler, Gmuer and Malamud 2015)
#   split the money by risk instead of 25% each (less money in the jumpy ETFs)  <- this one became 1B
import pandas as pd


def month_end_vol(prices, days=63):
    return prices.pct_change().rolling(days).std().resample("ME").last() * (252 ** 0.5)


def risk_weights(mom, vol, top_n=4, risk_rank=False, risk_weight=False, cash="BIL"):
    # with both False this is exactly strategy 1
    assets = [t for t in mom.columns if t != cash]
    table = pd.concat([mom, vol[assets].add_suffix("_vol")], axis=1).dropna()
    weights = pd.DataFrame(0.0, index=table.index, columns=mom.columns)

    for date, row in table.iterrows():
        ret = row[assets]
        v = pd.Series({t: row[f"{t}_vol"] for t in assets})
        score = ret / v if risk_rank else ret
        top = score.nlargest(top_n).index

        if risk_weight:
            share = (1 / v[top]) / (1 / v[top]).sum()
        else:
            share = pd.Series(1 / top_n, index=top)

        for t in top:
            if ret[t] > row[cash]:        # cash rule unchanged, on plain return
                weights.loc[date, t] += share[t]
            else:
                weights.loc[date, cash] += share[t]
    return weights
