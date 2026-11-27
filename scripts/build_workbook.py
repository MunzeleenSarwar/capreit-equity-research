"""Excel workbook: 8 sheets. Headers white text on dark blue. All figures from analysis files."""
import pandas as pd, numpy as np, json, os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

ROOT = os.path.expanduser("~/workspace/your_files/capreit-equity-research")
DATA = os.path.join(ROOT, "data")
S = pd.read_csv(os.path.join(DATA, "analysis_summary.csv"), index_col=0)
ST = pd.read_csv(os.path.join(DATA, "stress_tests.csv"), index_col=0)
V = pd.read_csv(os.path.join(DATA, "volatility_estimates.csv"), index_col=0)
MC = pd.read_csv(os.path.join(DATA, "vol_mc_efficiency.csv"), index_col=0)
SRC = pd.read_csv(os.path.join(DATA, "sources.csv"))
VAL = json.load(open(os.path.join(DATA, "valuation.json")))

HDR_FILL = PatternFill("solid", fgColor="1F3864")
HDR_FONT = Font(bold=True, color="FFFFFF")
BOLD = Font(bold=True)
wb = Workbook()

def sheet(name, headers, rows, widths=None, title=None):
    ws = wb.create_sheet(name) if name not in wb.sheetnames else wb[name]
    r0 = 1
    if title:
        ws.cell(row=1, column=1, value=title).font = Font(bold=True, size=12); r0 = 3
    for j, h in enumerate(headers, 1):
        c = ws.cell(row=r0, column=j, value=h); c.fill = HDR_FILL; c.font = HDR_FONT
        c.alignment = Alignment(wrap_text=True, vertical="top")
    for i, row in enumerate(rows, r0 + 1):
        for j, v in enumerate(row, 1):
            c = ws.cell(row=i, column=j, value=(None if (isinstance(v, float) and np.isnan(v)) else v))
            c.alignment = Alignment(wrap_text=True, vertical="top")
    for j, w in enumerate(widths or [22] * len(headers), 1):
        ws.column_dimensions[get_column_letter(j)].width = w
    ws.freeze_panes = ws.cell(row=r0 + 1, column=1)
    return ws

del wb["Sheet"]
ORDER = ["CAR.UN", "GRT.UN", "CHP.UN", "REI.UN", "SRU.UN", "AP.UN"]
CALLS = {"CAR.UN": ("BUY", 36.45, "Buy below 34.00"), "GRT.UN": ("HOLD", None, "Buy below 78.00"),
         "CHP.UN": ("HOLD", None, "Buy below 13.50"), "REI.UN": ("HOLD", None, "Buy below 19.50"),
         "SRU.UN": ("HOLD", None, "Buy below 25.00"), "AP.UN": ("SELL", None, "Avoid until debt to EBITDA below 10x")}
RANK = {"GRT.UN": 1, "CHP.UN": 2, "REI.UN": 3, "CAR.UN": 4, "SRU.UN": 5, "AP.UN": 6}

rows = [[S.loc[t, "name"], t, S.loc[t, "sector"], round(S.loc[t, "price"], 2), "30 Oct 2026",
         round(S.loc[t, "div_yield"], 2), round(S.loc[t, "p_ffo"], 2), CALLS[t][0], CALLS[t][1], CALLS[t][2], RANK[t]]
        for t in ORDER]
sheet("Summary & Calls", ["Trust", "Ticker", "Sector", "Price (CAD)", "Price date", "Yield (%)", "Price to FFO (x)",
                          "Rating", "Fair value (CAD, CAPREIT only)", "Condition", "Credit rank (1 strongest)"],
      rows, [26, 10, 24, 12, 12, 10, 13, 9, 16, 34, 13],
      title="Summary and calls. Prices at the close on 30 October 2026. Filing figures Q2 2026. Allied yield uses the Q2 2026 rate of 0.72 a year, before the cut to 0.072 a year from November 2026.")

rows = []
for t in ORDER:
    r = S.loc[t]
    rows.append([r["name"], t, round(r["price"], 2), round(r["ffo_q"], 3), round(r["ffo_ann"], 2),
                 (None if pd.isna(r["affo_q"]) else round(r["affo_q"], 3)), round(r["occ"], 1),
                 round(r["dist_ann"], 4), round(r["div_yield"], 2), round(r["p_ffo"], 2), round(r["payout_ffo"], 1),
                 (None if pd.isna(r["nav"]) else round(r["nav"], 2)),
                 (None if pd.isna(r["disc_nav"]) else round(r["disc_nav"], 1)), r["port"]])
sheet("Peer Comparison", ["Trust", "Ticker", "Price (CAD)", "FFO per unit Q2 (CAD)", "FFO per unit annualized (CAD)",
                          "AFFO per unit Q2 (CAD)", "Occupancy (%)", "Distribution a year (CAD)", "Yield (%)",
                          "Price to FFO (x)", "FFO payout (%)", "NAV per unit (CAD)", "Discount to NAV (%)", "Portfolio"],
      rows, [26, 10, 12, 15, 16, 15, 11, 15, 9, 12, 11, 13, 13, 44],
      title="Peer comparison. Blank cells are n/a: the figure could not be verified from a public source and was not estimated. RioCan NAV is a Scotia Capital analyst estimate, not company disclosed. RioCan FFO is core FFO as reported.")

rows = []
defs = [
 ("Rate base growth, REIT equivalent: total assets growth 2022 to 2025 (%)", "ta_growth", "A REIT has no regulated rate base. Growth of total assets is used as the property value equivalent."),
 ("Rate base CAGR, REIT equivalent: total assets CAGR 2022 to 2025 (%)", "ta_cagr", "Average yearly growth of total assets over three years."),
 ("ROE, fiscal 2025 (%)", "roe", "Net income divided by average equity. Includes property value changes, so it moves a lot."),
 ("FFO per unit, Q2 2026 (CAD)", "ffo_q", "Cash earnings from rent per unit for the quarter, as each trust reports it."),
 ("FFO per unit, annualized (CAD)", "ffo_ann", "Quarter FFO times four. A simple run rate, not a forecast."),
 ("Occupancy (%)", "occ", "Share of space or suites rented at 30 June 2026."),
 ("Operating margin proxy, fiscal 2025 (%)", "op_margin", "Operating income divided by revenue from financial data."),
 ("CAPREIT reported Canadian same property NOI margin, Q2 2026 (%)", "noi_margin", "Trust reported figure. Only CAPREIT figure verified in the sources reviewed."),
 ("Distribution payout ratio, FFO basis (%)", "payout_ffo", "Share of FFO paid out. Granite and SmartCentres figures are on adjusted FFO as those trusts report."),
 ("Price to FFO (x)", "p_ffo", "Price at 30 Oct 2026 divided by annualized FFO per unit."),
 ("Dividend yield (%)", "div_yield", "Yearly distribution divided by price at 30 Oct 2026."),
]
for label, col, note in defs:
    rows.append([label] + [(None if pd.isna(S.loc[t, col]) else round(S.loc[t, col], 2)) for t in ORDER] + [note])
sheet("Ratio Analysis", ["Ratio, plain meaning in the notes column"] + ORDER + ["What it means"],
      rows, [58] + [11] * 6 + [62],
      title="Ratio analysis. Utility definitions: rate base is the value of infrastructure a regulator lets a utility earn on. Rate base growth shows new building. Rate base CAGR is its average yearly growth. Utility ROE is the profit level the regulator allows. None of these regulated measures exist for a REIT, so the REIT equivalents shown here are used and labelled.")

bs = pd.read_csv(os.path.join(DATA, "bs_CAR.UN.csv"), index_col=0)
inc = pd.read_csv(os.path.join(DATA, "inc_CAR.UN.csv"), index_col=0)
yrs = ["2022-12-31", "2023-12-31", "2024-12-31", "2025-12-31"]
def gv(df, key, y):
    try: return round(float(df.loc[key, y]) / 1e6, 1)
    except Exception: return None
pairs = [("Total Revenue", "Total Revenue", inc), ("Operating Income", "Operating Income", inc),
         ("Net Income", "Net Income From Continuing And Discontinued Operation", inc),
         ("Total Assets", "Total Assets", bs), ("Total Debt", "Total Debt", bs),
         ("Equity", "Stockholders Equity", bs)]
rows = [[label, *[gv(df, key, y) for y in yrs]] for label, key, df in pairs]
sheet("CAPREIT Financials", ["CAPREIT, CAD millions", "Fiscal 2022", "Fiscal 2023", "Fiscal 2024", "Fiscal 2025"],
      rows, [24, 14, 14, 14, 14],
      title="CAPREIT annual financials from Yahoo Finance financial data via yfinance. Q2 2026 filing figures: FFO per unit 0.654, occupancy 97.5 percent, NAV per unit 54.38, debt to gross book value 41.2 percent, interest coverage 3.3 times.")

rows = []
for t in ["GRT.UN", "CHP.UN", "REI.UN", "CAR.UN", "SRU.UN", "AP.UN"]:
    r = S.loc[t]
    rows.append([RANK[t], r["name"], t, (None if pd.isna(r["debt_gbv"]) else round(r["debt_gbv"], 1)),
                 round(r["lev"], 2), (None if pd.isna(r["cov"]) else round(r["cov"], 2)),
                 (None if pd.isna(r["dsc"]) else round(r["dsc"], 2)),
                 (None if pd.isna(r["wam"]) else r["wam"]), (None if pd.isna(r["wa_rate"]) else r["wa_rate"]),
                 (None if pd.isna(r["var_share"]) else r["var_share"]), round(r["payout_ffo"], 1), r["liquidity"]])
sheet("Credit Risk", ["Credit rank", "Trust", "Ticker", "Debt ratio (%)", "Debt to EBITDA (x)", "Interest coverage (x)",
                      "Debt service coverage (x)", "Avg term (years)", "Avg rate (%)", "Variable share (%)",
                      "Payout (%)", "Liquidity"],
      rows, [10, 26, 10, 12, 14, 14, 15, 12, 11, 13, 10, 42],
      title="Credit risk at 30 June 2026. Debt ratio labels differ by trust: CAPREIT debt to gross book value, Granite net leverage ratio, Choice adjusted debt to total assets, SmartCentres debt to aggregate assets, Allied total indebtedness ratio. Coverage is n/a for Granite and RioCan: no figure could be verified and none was estimated.")

rows = [[ST.loc[t, "name"], t, ST.loc[t, "lev_base"], ST.loc[t, "lev_noi_down10"], ST.loc[t, "lev_noi_down20"],
         ST.loc[t, "cov_base"], ST.loc[t, "cov_noi_down10"], ST.loc[t, "cov_noi_down20"], ST.loc[t, "cov_rate_shock"],
         ST.loc[t, "cov_combined"], ST.loc[t, "var_share_used"], ST.loc[t, "wa_rate_used"], ST.loc[t, "interest_bill_rise_pct"]]
        for t in ["GRT.UN", "CHP.UN", "REI.UN", "CAR.UN", "SRU.UN", "AP.UN"]]
sheet("Stress Tests", ["Trust", "Ticker", "Debt to EBITDA base (x)", "After earnings -10% (x)", "After earnings -20% (x)",
                       "Coverage base (x)", "Coverage -10% (x)", "Coverage -20% (x)", "Coverage, rates +200 bps (x)",
                       "Coverage, combined (x)", "Variable share used (%)", "Avg rate used (%)", "Interest bill rise (%)"],
      rows, [26, 10, 14, 14, 14, 12, 12, 12, 15, 13, 14, 12, 13],
      title="Stress tests. Rate test: rates up 200 basis points on the variable share. Only SmartCentres disclosed its share (12 percent). For all others 20 percent repricing within a year is assumed and stated. Earnings tests cut operating earnings by 10 and 20 percent. Combined test applies the 20 percent cut and the rate rise together.")

rows = [["CAPREIT annualized FFO per unit (CAD)", VAL["car_ffo_ann"]],
        ["Peer median price to FFO, four peers without Allied (x)", round(VAL["peer_median_pffo_exAP"], 2)],
        ["Peer median price to FFO, all five peers (x)", round(VAL["peer_median_pffo_all"], 2)],
        ["Method 1 value, multiple method (CAD)", VAL["fv_multiple"]],
        ["CAPREIT NAV per unit, verified (CAD)", 54.38],
        ["NAV discount applied (%)", 30],
        ["Method 2 value, NAV method (CAD)", VAL["fv_nav"]],
        ["Fair value, average of the two methods (CAD)", VAL["fv"]],
        ["Price at 30 Oct 2026 (CAD)", VAL["price"]],
        ["Upside to fair value (%)", round(VAL["upside"], 1)],
        ["Rating", "BUY"], ["Buy below (CAD)", 34.00]]
sheet("Valuation", ["CAPREIT valuation item", "Value"], rows, [52, 16],
      title="Valuation. Allied is left out of the median because its price reflects a distressed office case. Sensitivity: at 10x value is 26.16, at 12x value is 31.39, at 15x value is 39.24. At a 20 percent NAV discount the NAV method gives 43.50.")

sheet("Sources", list(SRC.columns), SRC.values.tolist(), [10, 44, 14, 10, 20, 90, 20],
      title="Every filing figure used, with its source and period. Rows marked Gap noted are n/a on purpose: the figure could not be verified and was not estimated.")

out = os.path.join(ROOT, "reports", "CAPREIT_REIT_Analysis.xlsx")
wb.save(out)
print("saved", out, "sheets:", wb.sheetnames)
