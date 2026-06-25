"""
honest-backtester — Congressional trading test.
Tests whether following U.S. House disclosed purchases beats the S&P 500, the HONEST way:
entered at the DISCLOSURE date (not the trade date = look-ahead), net of costs, split
pre/post-2021. Free public data. Run: python congress_test.py
"""
import json, urllib.request, warnings, sys
import numpy as np, pandas as pd, yfinance as yf
warnings.filterwarnings("ignore")

# 1) Fetch House disclosures (free public mirror)
U="https://raw.githubusercontent.com/TattooedHead/house-stock-watcher-data/main/data/all_transactions.json"
req=urllib.request.Request(U, headers={"User-Agent":"Mozilla/5.0"})
data=json.load(urllib.request.urlopen(req, timeout=120))
df=pd.DataFrame(data)
print(f"raw disclosures: {len(df)}")

df["ticker"]=df["ticker"].astype(str).str.upper().str.strip()
df=df[df["ticker"].str.match(r'^[A-Z]{1,5}$', na=False)]
df["type"]=df["type"].astype(str).str.lower()
df["disc"]=pd.to_datetime(df["disclosure_date"], errors="coerce")
df["txn"]=pd.to_datetime(df["transaction_date"], errors="coerce")
buys=df[df["type"].str.contains("purchase")].dropna(subset=["disc","txn"]).copy()
# need 126d of forward data; keep disclosures up to ~2023-09 and from 2014
buys=buys[(buys["disc"]>="2014-01-01")&(buys["disc"]<="2023-09-30")]
buys=buys[buys["txn"]>="2013-06-01"]
# sanity: disclosure should be on/after transaction; drop bad rows
buys=buys[buys["disc"]>=buys["txn"]]
print(f"clean PURCHASES (valid ticker+dates, 2014..2023): {len(buys)} | unique tickers: {buys['ticker'].nunique()}")
print(f"median disclosure LAG (days txn->disclosure): {(buys['disc']-buys['txn']).dt.days.median():.0f}")

# 2) Download prices for all unique tickers + SPY (chunked)
tks=sorted(buys["ticker"].unique().tolist())
tks=[t for t in tks if t not in ("SPY",)]
panel={}
CH=40
for i in range(0,len(tks),CH):
    chunk=tks[i:i+CH]
    try:
        d=yf.download(chunk+(["SPY"] if i==0 else []), start="2013-06-01", end="2024-06-01",
                      interval="1d", progress=False, auto_adjust=True, threads=True)["Close"]
        if isinstance(d, pd.Series): d=d.to_frame()
        for c in d.columns: panel[c]=d[c]
    except Exception as e:
        pass
    print(f"  downloaded {min(i+CH,len(tks))}/{len(tks)} tickers...", file=sys.stderr)
P=pd.DataFrame(panel).sort_index().ffill()
if "SPY" not in P.columns:
    P["SPY"]=yf.download("SPY",start="2013-06-01",end="2024-06-01",progress=False,auto_adjust=True)["Close"]
print(f"price panel: {P.shape[1]} tickers, {P.shape[0]} days")

idx=P.index
def fwd_excess(entry_date, ticker, H, cost_bps=10):
    # entry = first trading day STRICTLY AFTER entry_date
    pos=idx.searchsorted(pd.Timestamp(entry_date), side="right")
    if pos>=len(idx) or pos+H>=len(idx): return None
    if ticker not in P.columns: return None
    e0,e1=idx[pos],idx[pos+H]
    s0,s1=P[ticker].iloc[pos],P[ticker].iloc[pos+H]
    b0,b1=P["SPY"].iloc[pos],P["SPY"].iloc[pos+H]
    if not (np.isfinite(s0) and np.isfinite(s1) and s0>0 and np.isfinite(b0) and np.isfinite(b1) and b0>0): return None
    stock=s1/s0-1; spy=b1/b0-1
    return (stock-spy) - cost_bps/10000.0   # excess return after round-trip cost

def analyze(label, basis_col, H):
    recs=[]
    for _,r in buys.iterrows():
        x=fwd_excess(r[basis_col], r["ticker"], H)
        if x is not None: recs.append((r["disc"].year, x))
    if not recs: return
    yrs=np.array([a for a,_ in recs]); ex=np.array([b for _,b in recs])
    def stat(mask):
        e=ex[mask]
        if len(e)<30: return f"n={len(e)} (too few)"
        t=e.mean()/(e.std()/np.sqrt(len(e)))
        return f"n={len(e):5d}  mean_excess={e.mean():+.2%}  hit={np.mean(e>0):.0%}  t={t:+.2f}"
    print(f"\n  [{label}]  hold {H} trading days, after 10bps cost, vs SPY:")
    print(f"    ALL years   : {stat(np.ones(len(ex),bool))}")
    print(f"    2014-2020   : {stat(yrs<2021)}")
    print(f"    2021-2023 OOS: {stat(yrs>=2021)}")

for H in (21,63,126):
    print(f"\n{'='*70}\n  HOLDING PERIOD: {H} trading days (~{H//21} month{'s' if H>21 else ''})\n{'='*70}")
    analyze("HYPE  (enter at TRANSACTION date = LOOK-AHEAD)", "txn", H)
    analyze("HONEST(enter at DISCLOSURE date = tradeable)  ", "disc", H)
