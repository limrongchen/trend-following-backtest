import pandas as pd

OFFENSIVE = ["SPY", "IWM", "QQQ", "VGK", "EWJ", "VWO", "VNQ", "DBC", "GLD", "TLT", "HYG", "LQD"]
DEFENSIVE = ["SHY", "IEF", "LQD"]
CANARY = ["VWO", "BND"]


def daa_weights(mom, top_n=6, breadth=2, offensive=OFFENSIVE, defensive=DEFENSIVE, canary=CANARY):
    # canaries decide how much goes to defense, momentum decides what to hold
    # breadth = how many bad canaries before it's 100% defensive (1 = any bad canary)
    needed = list(dict.fromkeys(offensive + defensive + canary))   # LQD is in both lists, keep it once
    mom = mom[needed].dropna()
    columns = list(dict.fromkeys(offensive + defensive))
    weights = pd.DataFrame(0.0, index=mom.index, columns=columns)

    for date, row in mom.iterrows():
        bad = int((row[canary] <= 0).sum())
        defend = min(1.0, bad / breadth)      # e.g. breadth 2, one bad canary -> 50% defense

        # attack part: the top N offensive ETFs, equal weight
        for t in row[offensive].nlargest(top_n).index:
            weights.loc[date, t] += (1 - defend) / top_n

        # defense part: all of it into the strongest defensive ETF
        best_def = row[defensive].idxmax()
        weights.loc[date, best_def] += defend

    return weights
