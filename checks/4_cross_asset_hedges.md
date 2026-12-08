# Check 4: cross-asset hedges, when do bonds protect stocks?

[Back to all checks](README.md)

A 60/40 portfolio assumes bonds go up when stocks fall. I checked how true that has been since 1986 (analysis only, nothing tuned, [`reports/hedges.py`](../reports/hedges.py)).

![Stocks vs bonds correlation](../reports/comparison/hedges.png)

| Average 1-year correlation, stocks vs long Treasuries | |
|---|---|
| 1980s | 0.30 |
| 1990s | 0.31 |
| 2000s | -0.19 |
| 2010s | -0.42 |
| 2020s | -0.04 |

Bonds were a hedge from about 2000 to 2021, but not before and not since. Even so, in the big crashes themselves long Treasuries went up in 9 of 11 selloffs. The two times they failed were both about inflation or oil:

| Selloff | Stocks | Long Treasuries | Commodities | Gold | Best hedge |
|---|---|---|---|---|---|
| 1990 Gulf War | -19.2% | -3.1% | **+37.4%** | | Commodities |
| 2000-02 dot-com | -47.4% | **+38.4%** | +6.7% | | Long Treasuries |
| 2007-09 GFC | -55.2% | **+25.1%** | -27.4% | +23.9% | Long Treasuries |
| 2020 COVID | -33.7% | **+14.2%** | -25.7% | -3.6% | Long Treasuries |
| 2022 inflation | -24.5% | -29.3% | **+21.4%** | -7.3% | Commodities |

All 11 selloffs are in [`reports/comparison/hedges.md`](../reports/comparison/hedges.md).

**Where strategy 1 hid.** In growth scares it held bonds (42% in 2007-09, 39% in 2000-02). In 2022 it held no bonds at all, and had 48% in cash and 22% in commodities instead. That's the real difference from 60/40: **60/40 assumes the hedge, momentum checks which hedge is working.** It only finds out with a lag, though, so in a fast crash it still gets hit first.

I turned this into [strategy 5](../strategies/hedged_60_40/): a 60/40 whose 40% goes to whichever hedges are working. It beat 60/40 in 2 of 3 periods and lost much less in 2022, but it lost about as much as 60/40 in the big crashes. The 60% in stocks decides the crash loss, not the hedge next to it.

So the fix had to be holding less stock in dangerous times. Adding **volatility scaling** ([strategy 6](../strategies/vol_scaled_60_40/): cut the stock part when SPY gets jumpy) beat the 60/40 in all three periods and lost less than strategy 5 in all 7 selloffs (2008: -12.5% vs -29.2%).

**Why this matters for the luck checks:** it explains why strategies 5 and 6 did well in 2019-2026 on every data set (bonds stopped hedging stocks in 2022, and they could switch away from bonds) but were only about even with 60/40 in training, when bonds hedged well.

## Sources

- **[mop]** [Moskowitz, Ooi and Pedersen (2012), Time Series Momentum](https://doi.org/10.1016/j.jfineco.2011.11.003): trend following across stocks, bonds, commodities and currencies.
- **[eh]** [Erb and Harvey (2006), The Strategic and Tactical Value of Commodity Futures](https://doi.org/10.2469/faj.v62.n2.4083): why a commodity index's return isn't just the spot price.
- Data: Vanguard Long-Term Treasury fund (VUSTX), Vanguard 500 fund (VFINX) and the ETFs, from Yahoo Finance.
