"""DAA (Defensive Asset Allocation): canaries decide how much to defend, momentum decides what to hold."""
import pandas as pd

OFFENSIVE = ["SPY", "IWM", "QQQ", "VGK", "EWJ", "VWO", "VNQ", "DBC", "GLD", "TLT", "HYG", "LQD"]
DEFENSIVE = ["SHY", "IEF", "LQD"]
CANARY    = ["VWO", "BND"]


# "Which canary" version (Rong's idea): where to hide depends on which canary is bad
HIDE_IF_BND_BAD = ["SHY", "BIL"]          # rates / inflation trouble: avoid bonds that lose when rates rise
HIDE_IF_ONLY_VWO_BAD = ["TLT", "IEF", "SHY"]  # growth scare: Treasuries usually go up


def daa_weights(mom, top_n=6, breadth=2, offensive=OFFENSIVE, defensive=DEFENSIVE, canary=CANARY,
                which_canary=False):
    """mom: month-end momentum table. Returns month-end target weights.
    breadth: how many bad canaries mean 100% defensive (1 = any bad canary, 2 = both).
    which_canary: if True, pick the defensive pool by which canary is bad (VWO = growth, BND = rates)."""
    extra = HIDE_IF_BND_BAD + HIDE_IF_ONLY_VWO_BAD if which_canary else []
    needed = list(dict.fromkeys(offensive + defensive + canary + extra))
    mom = mom[needed].dropna()                      # only months where every score exists
    weights = pd.DataFrame(0.0, index=mom.index, columns=list(dict.fromkeys(offensive + defensive + extra)))
    for date, row in mom.iterrows():
        bad = int((row[canary] <= 0).sum())          # how many canaries look bad
        defend = min(1.0, bad / breadth)             # share that goes to the defensive pool
        for t in row[offensive].nlargest(top_n).index:
            weights.loc[date, t] += (1 - defend) / top_n
        pool = defensive
        if which_canary and row["BND"] <= 0:
            pool = HIDE_IF_BND_BAD
        elif which_canary and row["VWO"] <= 0:
            pool = HIDE_IF_ONLY_VWO_BAD
        best_def = row[pool].idxmax()                # strongest ETF in the defensive pool
        weights.loc[date, best_def] += defend
    return weights
