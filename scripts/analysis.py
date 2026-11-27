"""Core analysis: verified Q2 2026 filing figures + yfinance prices (30 Oct 2026).
All filing figures below were verified from public sources (see sources.csv).
Price-derived figures are calculated here and saved for reports/Excel/notebook."""
import pandas as pd, numpy as np, json, os

ROOT = os.path.expanduser("~/workspace/your_files/capreit-equity-research")
DATA = os.path.join(ROOT, "data")

PRICE_DATE = "2026-10-30"
PRICES = {"CAR.UN": 31.01, "REI.UN": 21.16, "GRT.UN": 83.70, "AP.UN": 4.03, "CHP.UN": 14.74, "SRU.UN": 27.00}
NAMES = {"CAR.UN": "CAPREIT", "REI.UN": "RioCan REIT", "GRT.UN": "Granite REIT",
         "AP.UN": "Allied Properties REIT", "CHP.UN": "Choice Properties REIT", "SRU.UN": "SmartCentres REIT"}
SECTOR = {"CAR.UN": "Residential apartments", "REI.UN": "Retail, necessity based",
          "GRT.UN": "Industrial and logistics", "AP.UN": "Urban office",
          "CHP.UN": "Retail, grocery anchored", "SRU.UN": "Retail, Walmart anchored"}

# Verified filing figures, Q2 2026 (three months ended 30 Jun 2026) unless noted.
F = {
 "CAR.UN": dict(ffo_q=0.654, affo_q=None, occ=97.5, dist_ann=1.55, debt_gbv=41.2, lev=9.9, cov=3.3,
   dsc=1.8, wam=4.2, wa_rate=3.35, var_share=None, nav=54.38, payout_ffo=59.2, noi_margin=66.2,
   total_ffo_q=101.6, liquidity="179.8 available on facility, plus 34.7 cash", port="45,460 suites, investment properties $14,435m"),
 "REI.UN": dict(ffo_q=0.40, affo_q=None, occ=98.8, dist_ann=1.158, debt_gbv=None, lev=8.81, cov=None,
   dsc=None, wam=None, wa_rate=None, var_share=None, nav=22.50, payout_ffo=72.4, noi_margin=None,
   total_ffo_q=115.3, liquidity="About 700 available", port="164 properties, about 31m sq ft"),
 "GRT.UN": dict(ffo_q=1.56, affo_q=1.26, occ=98.0, dist_ann=3.5496, debt_gbv=32.0, lev=6.6, cov=None,
   dsc=None, wam=None, wa_rate=None, var_share=None, nav=None, payout_ffo=56.9, noi_margin=None,
   total_ffo_q=None, liquidity="About 1,200 (cash plus undrawn facility)", port="145 properties, 61.5m sq ft"),
 "AP.UN": dict(ffo_q=0.24, affo_q=0.17, occ=84.4, dist_ann=0.72, debt_gbv=49.8, lev=12.0, cov=2.0,
   dsc=None, wam=None, wa_rate=None, var_share=None, nav=None, payout_ffo=75.0, noi_margin=None,
   total_ffo_q=None, liquidity="Funded by asset sales, 321 secured of 500 target", port="179 rental properties, 14.1m sq ft"),
 "CHP.UN": dict(ffo_q=0.267, affo_q=0.217, occ=97.7, dist_ann=0.78, debt_gbv=40.4, lev=7.0, cov=3.2,
   dsc=3.0, wam=6.1, wa_rate=4.29, var_share=None, nav=14.73, payout_ffo=73.2, noi_margin=None,
   total_ffo_q=192.9, liquidity="About 1,500 available credit at Dec 2025", port="Canada largest REIT, grocery anchored"),
 "SRU.UN": dict(ffo_q=0.58, affo_q=0.52, occ=98.1, dist_ann=1.85, debt_gbv=45.0, lev=9.8, cov=2.5,
   dsc=None, wam=2.9, wa_rate=4.00, var_share=12.0, nav=None, payout_ffo=79.7, noi_margin=None,
   total_ffo_q=None, liquidity="715 (965 including accordion)", port="201 properties, 35.5m sq ft, assets about 12,100"),
}
# Notes: GRT debt_gbv is net leverage ratio 32% as disclosed (labelled as such in outputs).
# CHP debt_gbv is adjusted debt to total assets. AP debt_gbv is total indebtedness ratio.
# CHP cov 3.2x is interest coverage at 31 Dec 2025 (2025 annual highlights); Q2 debt service coverage 3.0x.
# REI nav 22.50 is Scotia Capital analyst NAV estimate, 5 Aug 2026, not company disclosed.
# AP dist_ann 0.72 was the rate in Q2 2026; cut to 0.072 a year from Nov 2026 (Q3 announcement, 28 Oct 2026).

def load_bs_inc(tk):
    bs = pd.read_csv(os.path.join(DATA, f"bs_{tk}.csv"), index_col=0)
    inc = pd.read_csv(os.path.join(DATA, f"inc_{tk}.csv"), index_col=0)
    return bs, inc

rows = []
for tk in PRICES:
    bs, inc = load_bs_inc(tk)
    ta = bs.loc["Total Assets"]; eq = bs.loc["Stockholders Equity"]
    ni = inc.loc["Net Income From Continuing And Discontinued Operation"]
    rev = inc.loc["Total Revenue"]; opinc = inc.loc["Operating Income"]
    ta22, ta25 = float(ta["2022-12-31"]), float(ta["2025-12-31"])
    cagr = (ta25 / ta22) ** (1 / 3) - 1
    avg_eq = (float(eq["2025-12-31"]) + float(eq["2024-12-31"])) / 2
    roe = float(ni["2025-12-31"]) / avg_eq * 100
    opm = float(opinc["2025-12-31"]) / float(rev["2025-12-31"]) * 100
    f = F[tk]; price = PRICES[tk]
    ffo_ann = f["ffo_q"] * 4
    rows.append(dict(ticker=tk, name=NAMES[tk], sector=SECTOR[tk], price=price, price_date=PRICE_DATE,
        ffo_q=f["ffo_q"], ffo_ann=ffo_ann, affo_q=f["affo_q"], occ=f["occ"], dist_ann=f["dist_ann"],
        div_yield=f["dist_ann"] / price * 100, p_ffo=price / ffo_ann, payout_ffo=f["payout_ffo"],
        debt_gbv=f["debt_gbv"], lev=f["lev"], cov=f["cov"], dsc=f["dsc"], wam=f["wam"],
        wa_rate=f["wa_rate"], var_share=f["var_share"], nav=f["nav"],
        disc_nav=((f["nav"] - price) / f["nav"] * 100) if f["nav"] else None,
        noi_margin=f["noi_margin"], total_ffo_q=f["total_ffo_q"], liquidity=f["liquidity"], port=f["port"],
        ta_2022=ta22 / 1e6, ta_2025=ta25 / 1e6, ta_cagr=cagr * 100, ta_growth=(ta25 / ta22 - 1) * 100,
        roe=roe, op_margin=opm, total_debt_yf=float(bs.loc["Total Debt", "2025-12-31"]) / 1e6,
        equity_yf=float(eq["2025-12-31"]) / 1e6, net_income_yf=float(ni["2025-12-31"]) / 1e6,
        revenue_yf=float(rev["2025-12-31"]) / 1e6))
S = pd.DataFrame(rows).set_index("ticker")
S.to_csv(os.path.join(DATA, "analysis_summary.csv"))

# Valuation for CAPREIT
peer_pffo = S.loc[["REI.UN", "GRT.UN", "AP.UN", "CHP.UN", "SRU.UN"], "p_ffo"]
peer_median_all = float(peer_pffo.median())
peer_median_exAP = float(S.loc[["REI.UN", "GRT.UN", "CHP.UN", "SRU.UN"], "p_ffo"].median())
car_ffo_ann = float(S.loc["CAR.UN", "ffo_ann"])
fv_multiple = peer_median_exAP * car_ffo_ann
fv_nav = float(S.loc["CAR.UN", "nav"]) * 0.70  # 30% discount to verified NAV
fv = (fv_multiple + fv_nav) / 2
VAL = dict(peer_median_pffo_all=peer_median_all, peer_median_pffo_exAP=peer_median_exAP,
           car_ffo_ann=car_ffo_ann, fv_multiple=round(fv_multiple, 2), fv_nav=round(fv_nav, 2),
           fv=round(fv, 2), price=float(S.loc["CAR.UN", "price"]),
           upside=(fv / float(S.loc["CAR.UN", "price"]) - 1) * 100)
with open(os.path.join(DATA, "valuation.json"), "w") as fh:
    json.dump(VAL, fh, indent=2)

# Stress tests: leverage stressed = lev/(1-shock); coverage stressed = cov*(1-shock);
# rate shock: interest bill rises by var_share*2.00/wa_rate in proportion (var 20% assumed if n/a, rate 4.0% assumed if n/a)
stress = []
for tk in PRICES:
    f = F[tk]; lev, cov = f["lev"], f["cov"]
    var = f["var_share"] if f["var_share"] is not None else 20.0
    rate = f["wa_rate"] if f["wa_rate"] is not None else 4.0
    int_rise = var / 100 * 2.00 / rate  # proportional rise in interest bill
    stress.append(dict(ticker=tk, name=NAMES[tk], lev_base=lev,
        lev_noi_down10=round(lev / 0.9, 2), lev_noi_down20=round(lev / 0.8, 2),
        cov_base=cov, cov_noi_down10=(round(cov * 0.9, 2) if cov else None),
        cov_noi_down20=(round(cov * 0.8, 2) if cov else None),
        cov_rate_shock=(round(cov / (1 + int_rise), 2) if cov else None),
        cov_combined=(round(cov * 0.8 / (1 + int_rise), 2) if cov else None),
        lev_combined=round(lev / 0.8, 2), var_share_used=var, wa_rate_used=rate,
        interest_bill_rise_pct=round(int_rise * 100, 1)))
ST = pd.DataFrame(stress).set_index("ticker")
ST.to_csv(os.path.join(DATA, "stress_tests.csv"))
print(S[["price", "ffo_ann", "div_yield", "p_ffo", "occ", "lev", "cov", "ta_cagr", "roe"]].round(2))
print(VAL)
print(ST.round(2))
