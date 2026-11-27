"""Build and execute the analysis notebook with outputs embedded."""
import nbformat as nbf, os
from nbclient import NotebookClient

ROOT = os.path.expanduser("~/workspace/your_files/capreit-equity-research")
nb = nbf.v4.new_notebook(metadata={"kernelspec": {"display_name": "Python 3", "name": "nbvenv"},
                                  "language_info": {"name": "python"}})
md = lambda t: nbf.v4.new_markdown_cell(t)
co = lambda t: nbf.v4.new_code_cell(t)

nb.cells = [
 md("# CAPREIT and Peer REITs: Equity, Credit, Ratio and Volatility Analysis\n"
    "Prices: Yahoo Finance via yfinance, to the close on 30 October 2026. Filing figures: Q2 2026 issuer releases and reports, verified figure by figure in data/sources.csv. Figures that could not be verified are n/a and are never estimated, apart from one stated stress test assumption."),
 co("import pandas as pd, numpy as np, json, os, sys\n"
    "import matplotlib\n"
    "matplotlib.use('Agg')\n"
    "import matplotlib.pyplot as plt\n"
    "from IPython.display import Image as DImage, display\n"
    "ROOT = os.path.expanduser('~/workspace/your_files/capreit-equity-research')\n"
    "DATA = os.path.join(ROOT, 'data')\n"
    "sys.path.insert(0, os.path.join(ROOT, 'scripts'))\n"
    "S = pd.read_csv(os.path.join(DATA, 'analysis_summary.csv'), index_col=0)\n"
    "ST = pd.read_csv(os.path.join(DATA, 'stress_tests.csv'), index_col=0)\n"
    "VAL = json.load(open(os.path.join(DATA, 'valuation.json')))\n"
    "closes = pd.read_csv(os.path.join(DATA, 'prices_combined_close.csv'), parse_dates=['Date'], index_col='Date')\n"
    "print('Price date for every price figure in this project: 30 October 2026')\n"
    "S[['name','price','ffo_ann','div_yield','p_ffo','occ','lev','cov']].round(2)"),
 md("## 1. Prices\nFive years of daily closes for all six trusts. Allied fell the most after office values dropped and, after the price date basis was set, a 90 percent distribution cut was announced with third quarter results on 28 October 2026."),
 co("fig, ax = plt.subplots(figsize=(10, 4))\n"
    "for c in closes.columns: ax.plot(closes.index, closes[c] / closes[c].iloc[0] * 100, label=c, lw=1.1)\n"
    "ax.set_title('Unit price rebased to 100, Jan 2021 to 30 Oct 2026'); ax.set_ylabel('Rebased price'); ax.legend(ncol=3, fontsize=8); ax.grid(alpha=.3)\n"
    "fig.tight_layout(); fig.savefig('/tmp/nb_price.png', dpi=130); plt.close(fig); display(DImage('/tmp/nb_price.png'))\n"
    "rets = pd.DataFrame({'1y %': (closes.iloc[-1]/closes.iloc[-253]-1)*100, '3y %': (closes.iloc[-1]/closes.iloc[-757]-1)*100, '5y %': (closes.iloc[-1]/closes.iloc[-1261]-1)*100})\n"
    "rets.round(1)"),
 md("## 2. Ratio analysis, with the utility terms handled plainly\n"
    "Rate base is a utility term: the value of infrastructure a regulator allows a utility to earn a return on. Rate base growth shows new building. Rate base CAGR is the average yearly growth of that base. Utility ROE is the allowed profit level on invested money.\n\n"
    "A REIT has no regulated rate base and no allowed return. The REIT equivalents used here are total assets growth and its CAGR from financial data, plus reported ROE defined as net income divided by average equity. FFO is the main REIT earnings measure: cash earnings from rent per unit. Occupancy is the share of space rented."),
 co("S[['name','ta_growth','ta_cagr','roe','ffo_q','ffo_ann','occ','op_margin','payout_ffo','div_yield','p_ffo']].round(2)"),
 md("CAPREIT total assets fell 14.7 percent from fiscal 2022 to fiscal 2025, a CAGR of minus 5.2 percent a year. Choice grew fastest at plus 2.1 percent a year. CAPREIT ROE was 2.2 percent in fiscal 2025. ROE includes property value changes for every trust, so FFO and coverage carry more weight than ROE in the calls."),
 md("## 3. Valuation and calls\nCAPREIT fair value uses two methods. Method 1: peer median price to FFO without Allied, times CAPREIT annualized FFO. Method 2: verified NAV of 54.38 at a 30 percent discount. Fair value is the average."),
 co("print(VAL)\n"
    "calls = pd.DataFrame({'Trust': S['name'], 'Price': S['price'], 'Price to FFO': S['p_ffo'].round(2),\n"
    " 'Rating': ['BUY','HOLD','HOLD','SELL','HOLD','HOLD']}, index=['CAR.UN','REI.UN','GRT.UN','AP.UN','CHP.UN','SRU.UN'])\n"
    "calls.loc['CAR.UN','Fair value'] = VAL['fv']\n"
    "calls"),
 md("## 4. Credit risk and stress tests\nDebt to EBITDA rises when earnings fall, because the same debt is carried by lower earnings. Coverage falls in direct proportion to an earnings cut. The rate test lifts rates by 200 basis points on the variable share of debt. Only SmartCentres disclosed its share, 12 percent. For the others, 20 percent repricing within a year is assumed and stated."),
 co("ST[['name','lev_base','lev_noi_down10','lev_noi_down20','cov_base','cov_rate_shock','cov_combined']].round(2)"),
 md("Credit ranking, strongest to weakest: Granite (6.6x), Choice (7.0x), RioCan (8.81x), CAPREIT (9.9x, coverage 3.3x), SmartCentres (9.8x, coverage 2.5x, payout near 90 percent of adjusted FFO), Allied (12.0x, coverage 2.0x, occupancy 84.4 percent). Coverage is n/a for Granite and RioCan because no figure could be verified. No figure was estimated for them."),
 md("## 5. What a candlestick actually knows\n"
    "Five volatility estimators run on the same real OHLC bars. Close to close uses closes only. Parkinson uses the high and low. Garman Klass uses all four prices. Rogers Satchell allows drift. Yang Zhang adds the overnight gap. A Monte Carlo bar simulator at true volatility of 20 percent measures how spread out each estimator is over short 20 day samples. A smaller spread means the same accuracy in fewer days."),
 co("from volatility import run_real_data, estimator_stats\n"
    "V = run_real_data()\n"
    "V[['Close to close','Parkinson','Garman Klass','Rogers Satchell','Yang Zhang','blend','mean_range_pct','deceptive_share_pct']].round(2)"),
 co("clean = estimator_stats(trials=300)\n"
    "jumped = estimator_stats(trials=300, jump_prob=0.10)\n"
    "mc = pd.DataFrame({'mean, no jumps': {k: round(v['mean'],1) for k,v in clean.items()}, 'spread, no jumps': {k: round(v['sd'],2) for k,v in clean.items()},\n"
    " 'mean, with jumps': {k: round(v['mean'],1) for k,v in jumped.items()}, 'spread, with jumps': {k: round(v['sd'],2) for k,v in jumped.items()}})\n"
    "mc"),
 md("Reading the Monte Carlo table. With no jumps, Garman Klass has the smallest spread at 1.08 vol points against 3.35 for close to close, so it reaches the same accuracy in about one tenth of the days. Range estimator means sit near 18 percent against the 20 percent truth because the simulator uses 78 steps per day and a stepped path understates the true high and low. That limit is stated, not hidden. With overnight jumps, range only estimators stay near 18 percent and miss the jump risk. Close to close and Yang Zhang capture the jump on average but with much wider spreads in short samples. On real bars, Allied close to close volatility of about 42 percent against range estimates near 30 percent shows the same point: its bad news landed overnight."),
 md("## 6. Conclusion\nCAPREIT: BUY, fair value 36.45 against a price of 31.01 at 30 October 2026, a 43.0 percent discount to verified NAV of 54.38, FFO per unit of 0.654 in Q2 2026, occupancy of 97.5 percent, debt to gross book value of 41.2 percent and interest coverage of 3.3 times. Peers: Granite HOLD, Choice HOLD, RioCan HOLD, SmartCentres HOLD, Allied SELL. Full sources in data/sources.csv and the workbook Sources sheet."),
]
path = os.path.join(ROOT, "capreit_analysis.ipynb")
nbf.write(nb, path)
client = NotebookClient(nb, timeout=600, kernel_name="nbvenv", resources={"metadata": {"path": ROOT}})
client.execute()
nbf.write(nb, path)
n_out = sum(1 for c in nb.cells if c.cell_type == "code" and c.get("outputs"))
print("executed notebook saved:", path, "| code cells with outputs:", n_out, "| total cells:", len(nb.cells))
