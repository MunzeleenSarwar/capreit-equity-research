"""Fetch prices and financials via yfinance for 6 TSX REITs. Cutoff 30 Oct 2026."""
import yfinance as yf
import pandas as pd, numpy as np, os, json

BASE = os.path.expanduser("~/workspace/your_files/capreit-equity-research/data")
os.makedirs(BASE, exist_ok=True)
TICKERS = {
    "CAR.UN": "CAR-UN.TO", "REI.UN": "REI-UN.TO", "GRT.UN": "GRT-UN.TO",
    "AP.UN": "AP-UN.TO", "CHP.UN": "CHP-UN.TO", "SRU.UN": "SRU-UN.TO",
}
prices = {}
summary = {}
for name, tk in TICKERS.items():
    t = yf.Ticker(tk)
    h = t.history(start="2021-01-01", end="2026-10-31", auto_adjust=False)
    h = h[h.index.tz_localize(None) <= "2026-10-30"] if h.index.tz is not None else h[h.index <= "2026-10-30"]
    h.to_csv(os.path.join(BASE, f"prices_{name}.csv"))
    prices[name] = h
    info = {}
    try:
        info = t.info or {}
    except Exception as e:
        info = {"error": str(e)}
    # financials
    try:
        bs = t.balance_sheet; bs.to_csv(os.path.join(BASE, f"bs_{name}.csv"))
    except Exception as e:
        print(name, "bs fail", e)
    try:
        inc = t.financials; inc.to_csv(os.path.join(BASE, f"inc_{name}.csv"))
    except Exception as e:
        print(name, "inc fail", e)
    summary[name] = {
        "ticker_yf": tk,
        "last_close": float(h["Close"].iloc[-1]) if len(h) else None,
        "last_date": str(h.index[-1].date()) if len(h) else None,
        "sharesOutstanding": info.get("sharesOutstanding"),
        "marketCap_info": info.get("marketCap"),
        "trailingPE": info.get("trailingPE"),
        "dividendYield_info": info.get("dividendYield"),
        "totalAssets_latest_bs": None,
    }
    print(name, summary[name]["last_date"], summary[name]["last_close"], "rows", len(h))

# combined closes
closes = pd.DataFrame({k: v["Close"] for k, v in prices.items()})
closes.index.name = "Date"
closes.to_csv(os.path.join(BASE, "prices_combined_close.csv"))
with open(os.path.join(BASE, "yf_summary.json"), "w") as f:
    json.dump(summary, f, indent=2, default=str)
print(closes.tail())
