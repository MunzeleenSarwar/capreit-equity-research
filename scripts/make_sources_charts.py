"""Write sources.csv (every filing figure with source and period) and all charts."""
import pandas as pd, numpy as np, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.expanduser("~/workspace/your_files/capreit-equity-research")
DATA, CH = os.path.join(ROOT, "data"), os.path.join(ROOT, "charts")
os.makedirs(CH, exist_ok=True)

S = pd.read_csv(os.path.join(DATA, "analysis_summary.csv"), index_col=0)
V = pd.read_csv(os.path.join(DATA, "volatility_estimates.csv"), index_col=0)
MC = pd.read_csv(os.path.join(DATA, "vol_mc_efficiency.csv"), index_col=0)

rows = [
 # ticker, figure, value, unit, period, source, source_type
 ("CAR.UN","Diluted FFO per unit",0.654,"CAD","Q2 2026","CAPREIT Reports Second Quarter 2026 Results, GlobeNewswire, 6 Aug 2026","Issuer release"),
 ("CAR.UN","Diluted FFO per unit, six months",1.249,"CAD","H1 2026","CAPREIT Q2 2026 release summary in Kalkine coverage of the release","Issuer release via summary"),
 ("CAR.UN","Total FFO",101.6,"CAD m","Q2 2026","CAPREIT Q2 2026 release, total FFO 101.6 vs 106.2 prior year","Issuer release"),
 ("CAR.UN","Occupancy, Canadian residential",97.5,"%","30 Jun 2026","CAPREIT Q2 2026 results release","Issuer release"),
 ("CAR.UN","Investment properties fair value",14434.5,"CAD m","30 Jun 2026","CAPREIT Q2 2026 results release","Issuer release"),
 ("CAR.UN","Suites",45460,"count","30 Jun 2026","CAPREIT Q2 2026 results release","Issuer release"),
 ("CAR.UN","NAV per unit, diluted",54.38,"CAD","30 Jun 2026","CAPREIT Q2 2026 results release","Issuer release"),
 ("CAR.UN","NAV total",8419.9,"CAD m","30 Jun 2026","CAPREIT Q2 2026 results release","Issuer release"),
 ("CAR.UN","Total debt to gross book value",41.2,"%","30 Jun 2026","CAPREIT Q2 2026 results release, financing metrics","Issuer release"),
 ("CAR.UN","Net debt to adjusted EBITDAFVA",9.9,"x","30 Jun 2026, trailing 12 months","CAPREIT Q2 2026 results release","Issuer release"),
 ("CAR.UN","Interest coverage ratio",3.3,"x","30 Jun 2026","CAPREIT Q2 2026 results release","Issuer release"),
 ("CAR.UN","Debt service coverage ratio",1.8,"x","30 Jun 2026","CAPREIT Q2 2026 results release","Issuer release"),
 ("CAR.UN","Weighted average mortgage rate",3.35,"%","30 Jun 2026","CAPREIT Q2 2026 results release","Issuer release"),
 ("CAR.UN","Weighted average mortgage term",4.2,"years","30 Jun 2026","CAPREIT Q2 2026 commentary on the release (average term 4.2 years)","Issuer release summary"),
 ("CAR.UN","Monthly distribution",0.12917,"CAD","2026 rate","CAPREIT distribution as stated in Q2 2026 coverage, 1.55 a year","Issuer"),
 ("CAR.UN","FFO payout ratio",59.2,"%","Q2 2026","CAPREIT Q2 2026 release, FFO payout ratio","Issuer release"),
 ("CAR.UN","Canadian same property NOI margin",66.2,"%","Q2 2026","CAPREIT Q2 2026 results release","Issuer release"),
 ("CAR.UN","Available facility capacity",179.8,"CAD m","30 Jun 2026","CAPREIT Q2 2026 results release","Issuer release"),
 ("CAR.UN","AFFO per unit","n/a","","Q2 2026","Not included in the portion of the Q2 2026 release reviewed. Marked n/a, not estimated","Gap noted"),
 ("REI.UN","Core FFO per unit, diluted",0.40,"CAD","Q2 2026","RioCan Q2 2026 earnings release, 4 Aug 2026","Issuer release"),
 ("REI.UN","Core FFO",115.3,"CAD m","Q2 2026","RioCan Q2 2026 earnings release","Issuer release"),
 ("REI.UN","Retail committed occupancy",98.8,"%","30 Jun 2026","RioCan Q2 2026 earnings release","Issuer release"),
 ("REI.UN","Adjusted spot debt to adjusted EBITDA",8.81,"x","30 Jun 2026, proportionate share","RioCan Q2 2026 MD&A figure as reported in dividend coverage review of the filing","Issuer MD&A via review"),
 ("REI.UN","Monthly distribution",0.0965,"CAD","Rate since Feb 2025","RioCan distribution history in Q4 2025 MD&A, reviewed Oct 2026. 1.158 a year","Issuer"),
 ("REI.UN","Available liquidity","About 700","CAD m","30 Jun 2026","RioCan Q2 2026 results commentary","Issuer commentary"),
 ("REI.UN","Unencumbered asset pool",9700,"CAD m, proportionate","30 Jun 2026","RioCan Q2 2026 results commentary","Issuer commentary"),
 ("REI.UN","2026 core FFO per unit guidance","1.60 to 1.62","CAD","Full year 2026","RioCan Q2 2026 earnings release","Issuer release"),
 ("REI.UN","NAV per unit",22.50,"CAD","5 Aug 2026 estimate","Scotia Capital RioCan research, NAVPS 22.50. Analyst estimate, not company disclosed","Analyst estimate"),
 ("REI.UN","Interest coverage ratio","n/a","","Q2 2026","Not verified from a public source reviewed for this package. Marked n/a","Gap noted"),
 ("GRT.UN","FFO per unit",1.56,"CAD","Q2 2026","Granite REIT Q2 2026 results and 5 Aug 2026 call","Issuer release and call"),
 ("GRT.UN","AFFO per unit",1.26,"CAD","Q2 2026","Granite REIT Q2 2026 call remarks","Issuer call"),
 ("GRT.UN","In place occupancy",98.0,"%","30 Jun 2026","Granite REIT Q2 2026 results","Issuer release"),
 ("GRT.UN","Investment properties fair value",9603.1,"CAD m","30 Jun 2026","Granite REIT 2026 Second Quarter Report, MD&A highlights","Issuer MD&A"),
 ("GRT.UN","Total debt",3201.3,"CAD m","30 Jun 2026","Granite REIT 2026 Second Quarter Report, MD&A highlights","Issuer MD&A"),
 ("GRT.UN","Net leverage ratio",32,"%","30 Jun 2026","Granite REIT 2026 Second Quarter Report","Issuer MD&A"),
 ("GRT.UN","Debt to EBITDA",6.6,"x","Q2 2026","Granite Q2 2026 call summary, debt to EBITDA 6.6x improved","Issuer call summary"),
 ("GRT.UN","Liquidity","About 1200","CAD m","30 Jun 2026","Granite Q2 2026 call summary, cash plus undrawn credit","Issuer call summary"),
 ("GRT.UN","Monthly distribution",0.2958,"CAD","Sep 2026 declaration","Granite distribution declaration, Business Wire, 17 Sep 2026. 3.5496 a year","Issuer declaration"),
 ("GRT.UN","AFFO payout ratio",70,"%","Q2 2026","Granite Q2 2026 results coverage of issuer figures","Issuer via coverage"),
 ("GRT.UN","Interest coverage ratio","n/a","","Q2 2026","Not verified from a public source reviewed for this package. Marked n/a","Gap noted"),
 ("GRT.UN","NAV per unit","n/a","","Q2 2026","Not verified from a public source reviewed for this package. Marked n/a","Gap noted"),
 ("AP.UN","FFO per unit",0.24,"CAD","Q2 2026","Allied Announces Second Quarter Results, GlobeNewswire, 28 Jul 2026. Excludes one time severance effect as described in the release","Issuer release"),
 ("AP.UN","AFFO per unit",0.17,"CAD","Q2 2026","Allied Q2 2026 release (0.172 in detailed coverage)","Issuer release"),
 ("AP.UN","Occupied area",84.4,"%","30 Jun 2026","Allied Q2 2026 investor presentation and results","Issuer"),
 ("AP.UN","Leased area",86.7,"%","30 Jun 2026","Allied Q2 2026 results","Issuer"),
 ("AP.UN","Net debt to EBITDA",12.0,"x","30 Jun 2026","Allied Q2 2026 release, improved from 12.3x in Q1","Issuer release"),
 ("AP.UN","Interest coverage ratio",2.0,"x","Trailing 12 months to Q2 2026","Allied filing figure reported in dividend coverage review of Q2 2026 MD&A","Issuer MD&A via review"),
 ("AP.UN","Total indebtedness ratio",49.8,"%","30 Jun 2026","Allied filing figure reported in dividend coverage review, covenant below 60%","Issuer MD&A via review"),
 ("AP.UN","Total debt",4080,"CAD m","30 Jun 2026","Allied Q2 2026 report coverage, debt down about 485 year over year","Issuer via coverage"),
 ("AP.UN","Distribution rate in Q2 2026",0.72,"CAD a year","Q2 2026","Allied annualized distribution 0.72 in Q2 2026 after the late 2025 cut from 1.80","Issuer via coverage"),
 ("AP.UN","Distribution cut, subsequent event",0.072,"CAD a year","From Nov 2026","Allied Q3 2026 announcement, 28 Oct 2026, monthly cut 90% to 0.006","Issuer announcement"),
 ("AP.UN","Net debt to EBITDA, subsequent",12.5,"x","30 Sep 2026","Allied Q3 2026 announcement","Issuer announcement"),
 ("AP.UN","FFO per unit, subsequent",0.194,"CAD","Q3 2026","Allied Q3 2026 announcement","Issuer announcement"),
 ("AP.UN","NAV per unit","n/a","","Q2 2026","Not verified from a public source reviewed for this package. Marked n/a","Gap noted"),
 ("CHP.UN","FFO per unit, diluted",0.267,"CAD","Q2 2026","Choice Properties Q2 2026 news release, 22 Jul 2026","Issuer release"),
 ("CHP.UN","AFFO per unit, diluted",0.217,"CAD","Q2 2026","Choice Properties 2026 Second Quarter Report","Issuer report"),
 ("CHP.UN","Occupancy",97.7,"%","30 Jun 2026","Choice Properties Q2 2026 release and quarterly report","Issuer"),
 ("CHP.UN","Adjusted debt",7600,"CAD m","30 Jun 2026","Choice Properties 2026 Second Quarter Report, key indicators","Issuer report"),
 ("CHP.UN","Adjusted debt to EBITDAFV",7.0,"x","30 Jun 2026","Choice Properties 2026 Second Quarter Report","Issuer report"),
 ("CHP.UN","Adjusted debt to total assets",40.4,"%","30 Jun 2026","Choice Properties 2026 Second Quarter Report","Issuer report"),
 ("CHP.UN","Debt service coverage",3.0,"x","30 Jun 2026","Choice Properties 2026 Second Quarter Report","Issuer report"),
 ("CHP.UN","Interest coverage ratio",3.2,"x","31 Dec 2025","Choice Properties 2025 annual results highlights","Issuer annual release"),
 ("CHP.UN","NAV per unit",14.73,"CAD","30 Jun 2026","Choice Properties 2026 Second Quarter Report","Issuer report"),
 ("CHP.UN","FFO payout ratio",73.2,"%","Q2 2026","Choice Properties 2026 Second Quarter Report","Issuer report"),
 ("CHP.UN","Distribution declared per unit",0.195,"CAD per quarter","Q2 2026","Choice Properties 2026 Second Quarter Report. 0.78 a year","Issuer report"),
 ("CHP.UN","Weighted average term to maturity",6.1,"years","30 Jun 2026","Choice Properties 2026 Second Quarter Report","Issuer report"),
 ("CHP.UN","Weighted average interest rate",4.29,"%","30 Jun 2026","Choice Properties 2026 Second Quarter Report","Issuer report"),
 ("CHP.UN","Unencumbered assets",14100,"CAD m","30 Jun 2026","Choice Properties 2026 Second Quarter Report","Issuer report"),
 ("SRU.UN","FFO per unit",0.58,"CAD","Q2 2026","SmartCentres Second Quarter Results for 2026, 6 Aug 2026","Issuer release"),
 ("SRU.UN","AFFO per unit, diluted",0.52,"CAD","Q2 2026","SmartCentres Q2 2026 release figures","Issuer release"),
 ("SRU.UN","In place and committed occupancy",98.1,"%","30 Jun 2026","SmartCentres Q2 2026 release","Issuer release"),
 ("SRU.UN","Adjusted debt to adjusted EBITDA",9.8,"x","30 Jun 2026","SmartCentres Q2 2026 release and call","Issuer"),
 ("SRU.UN","Interest coverage ratio",2.5,"x","30 Jun 2026","SmartCentres Q2 2026 filing figure reported in coverage reviews","Issuer via review"),
 ("SRU.UN","Debt to aggregate assets",45.0,"%","30 Jun 2026","SmartCentres Q2 2026 release","Issuer release"),
 ("SRU.UN","Weighted average term to maturity",2.9,"years","30 Jun 2026","SmartCentres Q2 2026 call","Issuer call"),
 ("SRU.UN","Weighted average interest rate",4.00,"%","30 Jun 2026","SmartCentres Q2 2026 figures","Issuer via review"),
 ("SRU.UN","Fixed rate share of debt",88,"%","30 Jun 2026","SmartCentres Q2 2026 call summary, 88% fixed, so 12% variable","Issuer call summary"),
 ("SRU.UN","Monthly distribution",0.15417,"CAD","2026 rate","SmartCentres distribution, 1.85 a year","Issuer"),
 ("SRU.UN","AFFO payout ratio",86.7,"%","Q2 2026","SmartCentres Q2 2026 release (90.5% on rolling 12 months)","Issuer release"),
 ("SRU.UN","Liquidity",715,"CAD m","30 Jun 2026","SmartCentres Q2 2026 call, 965 including accordion","Issuer call"),
 ("SRU.UN","NAV per unit","n/a","","Q2 2026","Not verified from a public source reviewed for this package. Marked n/a","Gap noted"),
 ("ALL","Unit prices, OHLC history, shares","See prices CSV files","CAD","To 30 Oct 2026 close","Yahoo Finance via yfinance, tickers with .TO suffix","Market data"),
 ("ALL","Total assets, equity, debt, net income, revenue","See bs and inc CSV files","CAD","Fiscal years 2022 to 2025 as returned","Yahoo Finance financial data via yfinance","Market data"),
]
src = pd.DataFrame(rows, columns=["ticker","figure","value","unit","period","source","source_type"])
src.to_csv(os.path.join(DATA, "sources.csv"), index=False)
print("sources rows:", len(src))

# ---------- charts ----------
plt.rcParams.update({"font.size": 9})
closes = pd.read_csv(os.path.join(DATA, "prices_combined_close.csv"), parse_dates=["Date"], index_col="Date")
reb = closes / closes.iloc[0] * 100
fig, ax = plt.subplots(figsize=(9, 4.2))
for c in reb.columns: ax.plot(reb.index, reb[c], label=c, lw=1.2)
ax.set_title("Unit price, rebased to 100 on 4 Jan 2021 (close, to 30 Oct 2026)")
ax.set_ylabel("Rebased price"); ax.legend(ncol=3, fontsize=8); ax.grid(alpha=.3)
fig.tight_layout(); fig.savefig(os.path.join(CH, "price_history.png"), dpi=160); plt.close(fig)

fig, ax = plt.subplots(figsize=(8, 3.8))
ax.bar(S.index, S["occ"], color="#3b6ea5"); ax.set_ylim(75, 102); ax.set_ylabel("Occupancy (%)")
ax.set_title("Occupancy at 30 Jun 2026 (%)")
for i, v in enumerate(S["occ"]): ax.text(i, v + .4, f"{v:.1f}", ha="center", fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(CH, "occupancy_comparison.png"), dpi=160); plt.close(fig)

fig, axes = plt.subplots(1, 2, figsize=(9, 3.8))
axes[0].bar(S.index, S["ffo_ann"], color="#3b6ea5"); axes[0].set_title("Annualized FFO per unit (Q2 2026 x 4, CAD)")
axes[0].set_ylabel("CAD per unit")
axes[1].bar(S.index, S["p_ffo"], color="#7a9e43"); axes[1].set_title("Price to FFO at 30 Oct 2026 (times)")
axes[1].set_ylabel("Times")
fig.tight_layout(); fig.savefig(os.path.join(CH, "ffo_comparison.png"), dpi=160); plt.close(fig)

fig, ax = plt.subplots(figsize=(7.5, 4.2))
sub = S.dropna(subset=["cov"])
ax.scatter(sub["lev"], sub["cov"], s=110, color="#3b6ea5")
for tk, r in sub.iterrows(): ax.annotate(tk, (r["lev"], r["cov"]), textcoords="offset points", xytext=(6, 6), fontsize=8)
ax.set_xlabel("Debt to EBITDA (times, lower is safer)"); ax.set_ylabel("Interest coverage (times, higher is safer)")
ax.set_title("Leverage against coverage, Q2 2026 (only REITs with verified coverage)")
ax.grid(alpha=.3); fig.tight_layout(); fig.savefig(os.path.join(CH, "leverage_coverage.png"), dpi=160); plt.close(fig)

rank = [("GRT.UN", 1), ("CHP.UN", 2), ("REI.UN", 3), ("CAR.UN", 4), ("SRU.UN", 5), ("AP.UN", 6)]
fig, ax = plt.subplots(figsize=(8, 3.6))
ax.barh([r[0] for r in rank][::-1], [r[1] for r in rank][::-1], color="#8c564b")
ax.set_xlabel("Credit rank (1 is strongest)"); ax.set_title("Credit ranking, strongest to weakest")
fig.tight_layout(); fig.savefig(os.path.join(CH, "credit_ranking.png"), dpi=160); plt.close(fig)

import json
val = json.load(open(os.path.join(DATA, "valuation.json")))
mults = np.array([10, 11, 12, 13, 13.32, 14, 15]); ffo = val["car_ffo_ann"]
fig, ax = plt.subplots(figsize=(8, 3.8))
ax.plot(mults, mults * ffo, marker="o", label="Value from FFO multiple")
ax.axhline(38.07, color="#7a9e43", ls="--", label="NAV at 30% discount, 38.07")
ax.axhline(31.01, color="#8c564b", ls=":", label="Price at 30 Oct 2026, 31.01")
ax.set_xlabel("Price to FFO multiple applied (times)"); ax.set_ylabel("Value per unit (CAD)")
ax.set_title("CAPREIT valuation sensitivity"); ax.legend(fontsize=8); ax.grid(alpha=.3)
fig.tight_layout(); fig.savefig(os.path.join(CH, "valuation_sensitivity.png"), dpi=160); plt.close(fig)

fig, axes = plt.subplots(1, 2, figsize=(10, 3.9))
cols = ["Close to close", "Parkinson", "Garman Klass", "Rogers Satchell", "Yang Zhang"]
x = np.arange(len(V.index))
for i, cn in enumerate(["CAR.UN"]):
    pass
w = 0.15
for i, cn in enumerate(cols):
    axes[0].bar(x + (i - 2) * w, V[cn], width=w, label=cn)
axes[0].set_xticks(x); axes[0].set_xticklabels(V.index, fontsize=7)
axes[0].set_title("Annualized volatility by estimator, last 504 days (%)")
axes[0].set_ylabel("Volatility (%)"); axes[0].legend(fontsize=6.5)
axes[1].bar(MC.index, MC["clean_sd"], color="#3b6ea5", label="No jumps")
axes[1].bar(MC.index, MC["jump_sd"], color="#c0504d", alpha=.75, label="With overnight jumps")
axes[1].set_title("Monte Carlo spread of each estimator, 20 days (vol points)")
axes[1].tick_params(axis="x", labelrotation=25, labelsize=7); axes[1].legend(fontsize=7)
fig.tight_layout(); fig.savefig(os.path.join(CH, "volatility_estimators.png"), dpi=160); plt.close(fig)
print("charts done:", sorted(os.listdir(CH)))
