# honest-backtester

> I built a 20-agent AI trading system, then used rigorous out-of-sample backtesting (and a second AI to cross-check) to prove it can't beat the market. This repo is the proof — the honest backtesting tools and the receipts.

Most "AI trading bot" backtests are lying to you — usually through one of two mistakes. This repo gives you small, dependency-light tools to test a trading strategy **honestly**, plus the data behind a finding worth seeing: the "follow Congress's trades" edge was real... until it went viral in 2021, and then it reversed.

## The headline finding: the Congress trade that died in 2021

Following U.S. House members' disclosed stock **purchases**, entered honestly at the **disclosure date** (not the trade date — you can't act on information you don't have yet), net of costs, vs the S&P 500:

| Holding period | Before 2021 | After 2021 (out-of-sample) |
|---|---|---|
| 3 months | **+0.55%** vs S&P (t +2.0) | **−1.55%** (t −4.8) |
| 6 months | **+1.27%** vs S&P (t +2.7) | **−2.77%** (t −6.2) |

10,697 disclosures, 2014–2023. A genuine, statistically significant edge **before** 2021 that **inverted** afterward — arbitraged away the moment the "Pelosi tracker" went viral. Classic efficient markets. Run it yourself: `python congress_test.py`.

## The two lies in every fake backtest

1. **Look-ahead bias** — using information the strategy couldn't have had yet (e.g. entering on a Congressman's *trade* date instead of the *disclosure* date). The honest tools here only ever use data available up to the decision day.
2. **Survivor / in-sample bias** — testing only on stocks that went up, or only on a period that happened to work (almost every classic strategy "works" because it dodges the 2008 crash). The tools here split in-sample vs out-of-sample and use fair, diversified universes.

## What's here

- **`honest_backtest.py`** — a no-look-ahead, target-position bake-off of canonical strategies (buy-and-hold, 200-day trend, 50/200 cross, 12-month momentum) with realistic costs. Spoiler: on a fair test, none reliably beats buy-and-hold on risk-adjusted return; trend rules only buy you smaller drawdowns.
- **`congress_test.py`** — the honest Congressional-trading test above (free public disclosure data).
- **`FINDINGS.md`** — the full results: ~20 strategies tested, zero durable edges.

## Run it

```bash
pip install -r requirements.txt
python honest_backtest.py --tickers SPY QQQ AAPL MSFT --start 2007-01-01 --end 2024-06-01
python congress_test.py
```

## The honest bottom line

You can't reliably beat the market with free, public signals — by the time you can act on them, they're priced in. The one durable benefit of these strategies is **risk management** (smaller drawdowns), not higher returns. Built and documented in public so you can learn this with code instead of with your savings.

*Educational only — not financial advice. Every number is reproducible from the code here.*

---
Built by Lee Davis · [Build & Bank](https://buildandbank-ai.netlify.app) — proof, not hype. MIT licensed.

**More of my work:** [vault-x](https://github.com/leegoldmd-beep/vault-x) (AI business-ops platform) · [ai-content-pipeline](https://github.com/leegoldmd-beep/ai-content-pipeline) · [all repos](https://github.com/leegoldmd-beep)
