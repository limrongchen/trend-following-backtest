"""Strategy 5: core + satellite. Core = 60/40 (SPY/IEF), always invested, so it catches rebounds.
Satellite = a momentum strategy, which protects in long crashes."""
CORE = {"SPY": 0.6, "IEF": 0.4}


def core_satellite_weights(base_weights, core_share):
    w = base_weights * (1 - core_share)
    for t, x in CORE.items():
        w[t] = w[t] + core_share * x
    return w


def smart_core_weights(base_weights, core_share, fast, cash="BIL"):
    """v2 'smart core': the core holds 60/40 only when SPY's fast return (e.g. last 2 months) beats cash.
    Otherwise the core sits in cash. fast = month-end fast momentum table, already shifted to trade dates."""
    w = base_weights * (1 - core_share)
    on = fast.reindex(w.index)["SPY"] > fast.reindex(w.index)[cash]
    for t, x in CORE.items():
        w[t] = w[t] + core_share * x * on.astype(float)
    w[cash] = w[cash] + core_share * (~on).astype(float)
    return w
