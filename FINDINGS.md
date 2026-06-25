# Findings — ~20 strategies tested, zero durable edges

All tested honestly: no look-ahead, realistic costs, out-of-sample split, fair/non-survivor universes.

## Canonical strategies (run `honest_backtest.py`)
On a fair multi-asset / diversified test, trend rules (SMA200, 50/200 cross, 12-month momentum)
do NOT beat buy-and-hold on risk-adjusted return out-of-sample. Their only durable benefit is
drawdown reduction (~1/3 smaller max drawdown) at roughly equal CAGR — risk management, not alpha.
On 5 survivor-bias mega-caps the trend edge looked real (Sharpe 0.87 vs 0.75); on diversified
ETFs, non-survivor laggards, and out-of-sample periods it evaporated to ~0 or negative.

## Multi-agent search (momentum, mean-reversion, sector rotation, calendar, pairs, vol-targeting, risk parity)
Each implemented + backtested out-of-sample. Every one failed. The recurring pattern: the apparent
edge came almost entirely from dodging the 2008 crash (a single event in the in-sample window);
post-2016 it vanished or reversed. The only "survivor," risk parity, beats the S&P on out-of-sample
Sharpe but its edge flips sign across windows and never beats a static 60/40 — i.e. drawdown
reduction, not alpha.

## Alternative data — Congressional trading (run `congress_test.py`)
The strongest free alt-data signal. Real, statistically significant edge 2014–2020
(+0.55% 3mo / +1.27% 6mo vs S&P); INVERTED out-of-sample 2021–2023 (−1.55% / −2.77%, t −4.8/−6.2)
once the "Pelosi tracker" went viral and the trade got crowded.

## Conclusion
No free, durable, risk-adjusted edge in simple price-based or free public-data strategies.
This is the efficient-markets reality. The durable, honest value is risk management — not beating
the market.
