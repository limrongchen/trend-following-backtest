# strategy 4: core + satellite
# core = a fixed SPY/IEF mix that's always invested, so it catches the rebounds
# satellite = one of my momentum strategies, which protects in long crashes
CORE = {"SPY": 0.6, "IEF": 0.4}


def core_satellite_weights(base_weights, core_share, stocks=0.6):
    # core_share of the money goes to the core: `stocks` of it in SPY, the rest in IEF
    w = base_weights * (1 - core_share)
    w["SPY"] = w["SPY"] + core_share * stocks
    w["IEF"] = w["IEF"] + core_share * (1 - stocks)
    return w


def smart_core_weights(base_weights, core_share, fast, cash="BIL"):
    # the "smart core" I tried: the core only holds 60/40 when SPY's fast return (last 2 months)
    # beats cash, otherwise it sits in cash. fast is already moved onto the trade dates
    w = base_weights * (1 - core_share)
    f = fast.reindex(w.index)
    on = f["SPY"] > f[cash]
    for t, x in CORE.items():
        w[t] = w[t] + core_share * x * on.astype(float)
    w[cash] = w[cash] + core_share * (~on).astype(float)
    return w
