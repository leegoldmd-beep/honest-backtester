"""
honest-backtester — canonical strategy bake-off, no look-ahead, honest costs.

Compares a few PRE-SPECIFIED, well-documented strategies (buy-and-hold, 200-day
trend, 50/200 cross, 12-month momentum) on the same data, the same way. Deliberately
NOT a parameter search — that's how you overfit yourself into a fake edge.

Model: target-position backtest. Each day t we pick a target position in {-1, 0, 1}
from data available THROUGH day t (no look-ahead). The portfolio earns
position(t) * return(t -> t+1). A turnover cost (bps) is charged on position changes.
Reports CAGR / Sharpe / MaxDD / %time-in-market + edge vs buy-and-hold.

Run:  python honest_backtest.py --tickers SPY QQQ AAPL MSFT --start 2007-01-01 --end 2024-06-01
"""
import argparse
import warnings

import numpy as np
import pandas as pd
import yfinance as yf

warnings.filterwarnings("ignore")

WARMUP = 252      # 1 year, so 200-day SMA / 12-mo momentum are defined
COST_BPS = 5.0    # charged per unit of position change


def strat_buy_hold(df):
    return pd.Series(1.0, index=df.index)


def strat_sma200(df):
    """Long when close > 200-day SMA, else flat (Faber-style trend)."""
    return (df["Close"] > df["Close"].rolling(200).mean()).astype(float)


def strat_sma_50_200(df):
    """Long when SMA50 > SMA200 (golden/death cross), else flat."""
    s50 = df["Close"].rolling(50).mean()
    s200 = df["Close"].rolling(200).mean()
    return (s50 > s200).astype(float)


def strat_momentum_12m(df):
    """Long when trailing 252-day return > 0 (time-series momentum), else flat."""
    return (df["Close"] / df["Close"].shift(252) - 1 > 0).astype(float)


STRATEGIES = {
    "BuyHold": strat_buy_hold,
    "SMA200": strat_sma200,
    "SMA50x200": strat_sma_50_200,
    "Mom12m": strat_momentum_12m,
}


def run(df, pos, warmup=WARMUP, cost_bps=COST_BPS):
    """Target-position backtest. position[t] (from data <= t) earns return t->t+1."""
    close = df["Close"].values
    p = pos.reindex(df.index).fillna(0.0).values
    equity, curve, rets, prev = 1.0, [], [], 0.0
    for t in range(warmup, len(df) - 1):
        equity *= (1.0 - abs(p[t] - prev) * cost_bps / 10000.0)   # cost on change
        equity *= (1.0 + p[t] * (close[t + 1] / close[t] - 1.0))  # earn next-day return
        curve.append(equity)
        rets.append(p[t] * (close[t + 1] / close[t] - 1.0))
        prev = p[t]
    curve, rets = np.array(curve), np.array(rets)
    if len(curve) == 0:
        return {}
    years = len(curve) / 252.0
    peak = np.maximum.accumulate(curve)
    return {
        "cagr": curve[-1] ** (1 / years) - 1 if years > 0 else 0.0,
        "sharpe": rets.mean() / rets.std() * np.sqrt(252) if rets.std() > 0 else 0.0,
        "max_dd": abs(float(np.min((curve - peak) / peak))),
        "time_in_mkt": float(np.mean(np.abs(p[warmup:len(df) - 1]) > 0)),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tickers", nargs="+", default=["SPY", "QQQ", "AAPL", "MSFT"])
    ap.add_argument("--start", default="2007-01-01")
    ap.add_argument("--end", default="2024-06-01")
    ap.add_argument("--cost_bps", type=float, default=COST_BPS)
    a = ap.parse_args()

    print("\nhonest-backtester — canonical strategies, honest costs, no look-ahead")
    print(f"{a.start} -> {a.end} | cost {a.cost_bps:.0f} bps/turn\n")
    agg = {k: [] for k in STRATEGIES}
    for tk in a.tickers:
        df = yf.Ticker(tk).history(start=a.start, end=a.end, interval="1d")
        if df.empty or len(df) < WARMUP + 60:
            print(f"  {tk}: skip ({len(df)} bars)")
            continue
        bh = run(df, STRATEGIES["BuyHold"](df), cost_bps=a.cost_bps)
        print(f"  {tk}  {'CAGR':>8} {'Sharpe':>7} {'MaxDD':>7} {'%inMkt':>7} {'vs B&H':>9}")
        for name, fn in STRATEGIES.items():
            m = run(df, fn(df), cost_bps=a.cost_bps)
            agg[name].append(m)
            edge = "" if name == "BuyHold" else f"{m['cagr'] - bh['cagr']:+.1%}"
            print(f"  {name:11} {m['cagr']:>+7.1%} {m['sharpe']:>7.2f} "
                  f"{m['max_dd']:>7.1%} {m['time_in_mkt']:>7.0%} {edge:>9}")
        print()

    print("AVERAGE ACROSS TICKERS")
    bh_c = np.mean([m["cagr"] for m in agg["BuyHold"]]) if agg["BuyHold"] else 0
    for name in STRATEGIES:
        ms = agg[name]
        if not ms:
            continue
        c = np.mean([m["cagr"] for m in ms]); s = np.mean([m["sharpe"] for m in ms])
        d = np.mean([m["max_dd"] for m in ms])
        tag = "<-- baseline" if name == "BuyHold" else f"edge {c - bh_c:+.1%}/yr, DD {d:.0%}"
        print(f"  {name:11} CAGR {c:>+6.1%}  Sharpe {s:.2f}  MaxDD {d:.0%}   {tag}")
    print("\nTrend rules usually win on RISK (Sharpe/MaxDD), not raw return — and even that")
    print("is mostly survivor bias on these winners. See FINDINGS.md.")


if __name__ == "__main__":
    main()
