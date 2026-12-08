# strategy 5: 60/40 where the 40% isn't always bonds. every month it picks the hedges that are working now.
# H1 picks by momentum (which hedge is going up), H2 by correlation (which one doesn't move with stocks)
import pandas as pd


def hedge_weights(prices, hedges, stock="SPY", cash="BIL", stock_share=0.6, picks=2,
                  how="momentum", mom=None, corr_days=63):
    month_end_index = prices.resample("ME").last().index
    hedge_share = (1 - stock_share) / picks
    daily = prices.pct_change(fill_method=None)
    rows = {}
    for date in month_end_index:
        w = {t: 0.0 for t in [stock] + hedges + [cash]}
        w[stock] = stock_share
        if how == "momentum":
            if date not in mom.index or mom.loc[date, hedges + [cash]].isna().any():
                continue
            row = mom.loc[date]
            for t in row[hedges].nlargest(picks).index:
                if row[t] > row[cash]:
                    w[t] += hedge_share
                else:
                    w[cash] += hedge_share
        else:
            recent = daily.loc[:date].tail(corr_days)
            if len(recent) < corr_days or recent[hedges + [stock]].isna().any().any():
                continue
            corr = recent[hedges].corrwith(recent[stock])
            for t in corr.nsmallest(picks).index:
                w[t] += hedge_share
        rows[date] = w
    return pd.DataFrame(rows).T


def vol_scaled(weights, prices, target, days, stock="SPY", cash="BIL"):
    # 5V: cut the stock part when SPY is jumpy. scale = min(1, target / recent vol), the cut goes to cash.
    # weights are month-end weights from hedge_weights; vol is measured over the last `days` up to that month-end
    vol = prices[stock].pct_change(fill_method=None).rolling(days).std() * (252 ** 0.5)
    vol = vol.resample("ME").last().reindex(weights.index)
    scale = (target / vol).clip(upper=1.0)
    w = weights.copy()
    cut = w[stock] * (1 - scale)
    w[stock] = w[stock] - cut
    w[cash] = w[cash] + cut
    return w.dropna()
