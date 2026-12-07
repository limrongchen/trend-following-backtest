import pandas as pd


def ma_filter_weights(signal, cash="BIL", method="slots"):
    """
    signal : True/False table (month-ends x ETFs) from above_moving_average
    method : "slots" -> each risky ETF has a fixed 1/N seat, empty seats go to cash (Method 2)
             "equal" -> split the money equally among the ETFs that are on   (Method 1)
    return : weights table, each row sums to 1
    """
    risky = [t for t in signal.columns if t != cash]       # the 7 ETFs we judge (everything except cash)
    weights = pd.DataFrame(0.0, index=signal.index, columns=signal.columns)

    for date, row in signal.iterrows():                     # one month-end at a time
        on = [t for t in risky if row[t]]                   # ETFs above their average this month

        if method == "slots":                               # Method 2
            for t in on:
                weights.loc[date, t] = 1 / len(risky)        # fixed seat: 1/7
            weights.loc[date, cash] = 1 - len(on) / len(risky)   # empty seats -> cash

        else:                                               # Method 1 ("equal")
            if len(on) == 0:
                weights.loc[date, cash] = 1.0               # nothing trending -> all cash
            else:
                for t in on:
                    weights.loc[date, t] = 1 / len(on)    # split among the ones that are on

    return weights
