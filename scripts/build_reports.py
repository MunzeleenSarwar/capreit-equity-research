"""Build both PDF reports. Black text only. Charts may use colour.
No first person. No em dashes. Author name only at the top."""
import pandas as pd, numpy as np, json, os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                                Image, PageBreak, KeepTogether)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT

ROOT = os.path.expanduser("~/workspace/your_files/capreit-equity-research")
DATA, CH, REP = (os.path.join(ROOT, d) for d in ("data", "charts", "reports"))
S = pd.read_csv(os.path.join(DATA, "analysis_summary.csv"), index_col=0)
ST = pd.read_csv(os.path.join(DATA, "stress_tests.csv"), index_col=0)
V = pd.read_csv(os.path.join(DATA, "volatility_estimates.csv"), index_col=0)
MC = pd.read_csv(os.path.join(DATA, "vol_mc_efficiency.csv"), index_col=0)
VAL = json.load(open(os.path.join(DATA, "valuation.json")))
PDATE = "30 October 2026"

def st(name, **kw):
    base = dict(fontName="Helvetica", fontSize=9.5, leading=13.5, textColor=colors.black, alignment=TA_LEFT)
    base.update(kw); return ParagraphStyle(name, **base)
TITLE = st("t", fontName="Helvetica-Bold", fontSize=17, leading=21)
SUB = st("s", fontSize=10.5, leading=14)
H = st("h", fontName="Helvetica-Bold", fontSize=11.5, leading=15, spaceBefore=10, spaceAfter=4)
B = st("b")
SM = st("sm", fontSize=8, leading=10.5)
CELL = st("c", fontSize=8, leading=10.5)
CELLB = st("cb", fontName="Helvetica-Bold", fontSize=8, leading=10.5)

def P(t, style=B): return Paragraph(t, style)
def HD(t): return Paragraph(t, H)
def tbl(data, widths, header=True):
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    style = [("GRID", (0, 0), (-1, -1), 0.4, colors.black), ("VALIGN", (0, 0), (-1, -1), "TOP"),
             ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
             ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
    t.setStyle(TableStyle(style)); return t
def cells(row, bold_first=False):
    return [Paragraph(str(x), CELLB if (bold_first and i == 0) else CELL) for i, x in enumerate(row)]
def img(name, w=170 * mm):
    from PIL import Image as PILImage
    p = os.path.join(CH, name); iw, ih = PILImage.open(p).size
    return Image(p, width=w, height=w * ih / iw)
def footer(canvas, doc):
    canvas.saveState(); canvas.setFont("Helvetica", 7.5); canvas.setFillColor(colors.black)
    canvas.drawString(15 * mm, 10 * mm, "Prices at the close on 30 October 2026. Filing figures are Q2 2026 unless stated. See Sources sheet and README for limits.")
    canvas.drawRightString(195 * mm, 10 * mm, f"Page {doc.page}"); canvas.restoreState()
def f2(x): return "n/a" if pd.isna(x) else f"{x:.2f}"
def f1(x): return "n/a" if pd.isna(x) else f"{x:.1f}"
def pc(x): return "n/a" if pd.isna(x) else f"{x:.1f}%"

car = S.loc["CAR.UN"]
CALLS = [("CAR.UN", "BUY", "36.45", "Buy below 34.00"), ("GRT.UN", "HOLD", "n/a", "Buy below 78.00"),
         ("CHP.UN", "HOLD", "n/a", "Buy below 13.50"), ("REI.UN", "HOLD", "n/a", "Buy below 19.50"),
         ("SRU.UN", "HOLD", "n/a", "Buy below 25.00"), ("AP.UN", "SELL", "n/a", "Avoid until debt to EBITDA is below 10 times")]

# ================= EQUITY REPORT =================
E = []
E += [P("CAPREIT (TSX: CAR.UN) Equity Research Report", TITLE),
      P("Munzeleen Sarwar", SUB),
      P(f"Price date: {PDATE}. Price: $31.01. Sector: residential apartments. Currency: Canadian dollars.", SUB), Spacer(1, 4)]
E += [HD("Summary and rating")]
E += [P("<b>Rating: BUY. Fair value: $36.45 per unit.</b> The price of $31.01 sits 17.6 percent below the fair value of $36.45 and 43.0 percent below the reported net asset value of $54.38 per unit. The discount is wide. Operations are steady, with 97.5 percent occupancy and a 66.2 percent Canadian same property net operating income margin in the second quarter of 2026. The main concern is debt. Net debt was 9.9 times adjusted earnings before interest, tax, depreciation, amortization and fair value changes, up from 9.0 times a year earlier. The buy case rests on the discount closing part way, not on fast growth.")]
E += [tbl([cells(["Measure (Q2 2026 unless stated)", "CAPREIT", "Note"], False)] +
          [cells(r) for r in [
            ["FFO per unit, quarter", "$0.654", "Down 1.1 percent year over year"],
            ["FFO per unit, annualized (quarter x 4)", "$2.62", "Used for price to FFO"],
            ["Occupancy, Canadian residential", "97.5%", "At 30 June 2026"],
            ["Distribution", "$1.55 a year", "Payout 59.2 percent of FFO"],
            ["Yield at $31.01", "5.0%", "Distribution divided by price"],
            ["Price to FFO", "11.9 times", "Lowest of the group except Allied and SmartCentres"],
            ["Debt to gross book value", "41.2%", "Up from 38.5 percent a year earlier"],
            ["Interest coverage", "3.3 times", "Down from 3.4 times"],
            ["NAV per unit", "$54.38", "Price is a 43.0 percent discount"]]],
          [62 * mm, 32 * mm, 76 * mm])]
E += [P("FFO means funds from operations. It is the cash earnings measure used for real estate trusts. It adds back non cash property value changes so the rent result can be seen clearly. NAV means net asset value. It is the value of the properties less debt, divided by units.", SM)]
E += [HD("Calls on all six trusts")]
rows = [["Trust", "Price ($)", "Rating", "Fair value ($)", "Condition"]]
for tk, rating, fv, cond in CALLS:
    rows.append([f"{S.loc[tk,'name']} ({tk})", f"{S.loc[tk,'price']:.2f}", rating, fv, cond])
E += [tbl([cells(r) for r in rows], [52 * mm, 20 * mm, 20 * mm, 24 * mm, 54 * mm])]
E += [HD("Company overview")]
E += [P("CAPREIT is the largest listed landlord of rental apartments in Canada. At 30 June 2026 the trust held 45,460 suites and investment properties with a fair value of $14,435 million. Most suites are in Canada. A smaller European holding is being sold in stages. The trust buys older apartment buildings, improves them, and holds them for rent. Rent comes from many tenants on short leases, so no single tenant can cause a large loss. That spread of tenants is the main strength of the model.")]
E += [P("Second quarter 2026 results were flat. Revenue and rent grew slowly. Same property net operating income in Canada rose 0.9 percent and the margin held at 66.2 percent. FFO per unit fell 1.1 percent to $0.654 because sold properties no longer add income and interest costs rose. Unit buybacks cut the unit count by about 3.4 percent and softened the fall. A net loss of $64.0 million was reported for the quarter. The loss came from lower property values on paper, not from rent operations. FFO is the better guide to the rent business.")]
E += [img("price_history.png")]
E += [P("Figure 1. Unit prices for all six trusts, rebased to 100 at the start of 2021. Allied fell the most. Granite and Choice held up best over the full period.", SM)]
E += [HD("Portfolio and occupancy")]
E += [P("Occupancy means the share of space or suites that is rented. Higher occupancy means more stable rent income. CAPREIT reported 97.5 percent occupancy in the Canadian residential portfolio at 30 June 2026, down from 98.3 percent a year earlier and above the national average of 95.3 percent quoted in its results call. Occupied average monthly rent was $1,738, up 2.3 percent year over year on a same property basis. Rent growth on new leases slowed. Renewal rents rose 2.3 percent while turnover rents fell 1.2 percent in the quarter. With occupancy already high, future growth must come from rent per suite and cost control, not from filling empty suites.")]
E += [img("occupancy_comparison.png", 150 * mm)]
E += [P("Figure 2. Occupancy at 30 June 2026. Allied office occupancy of 84.4 percent is far below the rest of the group. All other trusts sit between 97.5 and 98.8 percent.", SM)]
E += [HD("Ratio analysis")]
E += [P("<b>Rate base growth.</b> Rate base is a utility term. For a regulated utility, the rate base is the value of the pipes, wires and plants the regulator allows the company to earn a return on. Rate base growth shows how much new infrastructure a utility is building or upgrading. A growing rate base usually points to higher allowed earnings later. <b>A real estate trust has no regulated rate base.</b> No regulator sets its return. The closest real estate measure is the growth of the property portfolio value, called gross book value in trust reports, or total assets in standard financial data. That growth is used here in place of rate base growth, and the change is stated plainly so the two ideas are not confused.")]
E += [P("<b>Rate base compound annual growth rate.</b> For a utility, this is the average yearly growth rate of the rate base. It shows whether long term growth is steady. For this group, the property value measure is total assets from financial data. CAPREIT total assets fell from $17,742 million in fiscal 2022 to $15,132 million in fiscal 2025. That is a fall of 14.7 percent in total, or minus 5.2 percent a year on average. The fall reflects property sales and lower property values, not a shrinking rent roll alone. CAPREIT investment property fair value was $14,435 million at June 2026, close to $14,481 million a year earlier. Choice grew fastest at plus 2.1 percent a year. Allied fell fastest at minus 8.1 percent a year. Full figures sit in the peer table below.")]
E += [P("<b>Return on equity (ROE).</b> For a utility, ROE in the user material means the profit level regulators allow on invested money. For any listed company, reported ROE is net income divided by average equity. It shows what accounting profit was earned on the owners capital. CAPREIT ROE for fiscal 2025 was 2.2 percent, using net income of $197 million and average equity of $8,894 million from financial data. The figure is low and it moves a lot year to year for all trusts, because net income includes property value changes that are not cash. Granite had the highest ROE at 6.1 percent. Allied was minus 27.7 percent after large property value losses. ROE is a weak guide for trusts on its own. FFO and coverage ratios carry more weight in the calls.")]
E += [P("<b>Funds from operations (FFO).</b> FFO is the main earnings measure for a trust. It starts from net income and removes property value changes and other non cash items. What is left is close to the cash the properties bring in from rent, after interest and running costs, before upkeep spending. CAPREIT FFO was $101.6 million in the quarter, or $0.654 per unit. Annualized, that is $2.62 per unit. Granite grew FFO per unit fastest, up 12.2 percent year over year. Allied FFO per unit fell and fell again in the third quarter to $0.194.")]
E += [P("<b>Other ratios.</b> Net operating income margin shows how much rent is left after property running costs. CAPREIT reported 66.2 percent for the Canadian same property portfolio. The payout ratio shows how much of FFO is paid out. CAPREIT paid 59.2 percent, the lowest of the group, which leaves more cash to cut debt or buy back units. Price to FFO compares the unit price with annualized FFO per unit. Lower is cheaper, if quality is equal. Dividend yield is the yearly distribution divided by the price.")]
rows = [["Ratio", "CAPREIT", "RioCan", "Granite", "Allied", "Choice", "SmartCentres"]]
def grow(tk, col): return pc(S.loc[tk, col])
rows += [
 ["Price at 30 Oct 2026 ($)", *[f"{S.loc[t,'price']:.2f}" for t in S.index]],
 ["FFO per unit, Q2 2026 ($)", *[f2(S.loc[t,'ffo_q']) for t in S.index]],
 ["FFO per unit, annualized ($)", *[f2(S.loc[t,'ffo_ann']) for t in S.index]],
 ["Occupancy (%)", *[f1(S.loc[t,'occ']) for t in S.index]],
 ["Yield (%)", *[pc(S.loc[t,'div_yield']) for t in S.index]],
 ["Price to FFO (times)", *[f2(S.loc[t,'p_ffo']) for t in S.index]],
 ["FFO payout ratio (%)", *[f1(S.loc[t,'payout_ffo']) for t in S.index]],
 ["Total assets CAGR 2022 to 2025 (%)", *[pc(S.loc[t,'ta_cagr']) for t in S.index]],
 ["ROE, fiscal 2025 (%)", *[pc(S.loc[t,'roe']) for t in S.index]],
 ["Operating margin proxy (%)", *[pc(S.loc[t,'op_margin']) for t in S.index]],
]
E += [tbl([cells(r) for r in rows], [52 * mm] + [19.7 * mm] * 6)]
E += [P("Notes. RioCan FFO is core FFO as the trust reports it. Allied yield uses the distribution rate in place in Q2 2026, $0.72 a year. Allied cut the rate to $0.072 a year from November 2026, after the price date. At the new rate the yield at $4.03 is 1.8 percent. Operating margin proxy is operating income divided by revenue from financial data. It is a proxy, not the trust reported net operating income margin.", SM)]
E += [img("ffo_comparison.png")]
E += [P("Figure 3. Left: annualized FFO per unit. Unit counts and unit prices differ, so the level alone does not rank value. Right: price to FFO, where Allied looks cheap only because its price fell ahead of a distribution cut and a third quarter FFO fall.", SM)]
E += [HD("Peer comparison")]
E += [P("RioCan owns necessity based retail centres. Occupancy hit a record 98.8 percent and same property net operating income grew 4.3 percent. Core FFO per unit rose 5.3 percent to $0.40. The trust is selling its residential arm and using the cash to cut debt. The rating is HOLD. The price of $21.16 is close to the analyst net asset value estimate of $22.50 and the yield of 5.5 percent is fair, with no clear discount to buy into.")]
E += [P("Granite owns warehouses and logistics buildings in North America and Europe. It had the best quarter in the group. FFO per unit rose 12.2 percent, occupancy rose to 98.0 percent, and debt fell. The rating is HOLD at $83.70 because quality is already in the price at 13.4 times FFO. The buy level is below $78.00. Granite is the strongest credit in the group, as the credit report shows.")]
E += [P("Choice Properties is the largest trust in Canada by assets and is anchored by Loblaw grocery stores. Results were steady. FFO per unit rose 0.8 percent, occupancy was 97.7 percent, and the price of $14.74 sits almost exactly on the reported net asset value of $14.73 per unit. A large purchase of First Capital centres is due to close in the fourth quarter and will lift debt to about 8.5 times earnings at closing, by company guidance given with the deal. The rating is HOLD until that debt path is clear. The buy level is below $13.50.")]
E += [P("SmartCentres owns Walmart anchored retail centres. Occupancy was 98.1 percent and FFO per unit was flat at $0.58. The yield of 6.9 percent is the highest in the group at normal rates, but the payout takes 86.7 percent of adjusted FFO and debt is 9.8 times earnings with a short average term of 2.9 years. The rating is HOLD for income holders. The buy level is below $25.00.")]
E += [P("Allied owns urban office buildings. It is the clear problem case. Occupancy was 84.4 percent, debt was 12.0 times earnings in the second quarter and 12.5 times in the third, and the board cut the monthly distribution by 90 percent from November 2026 to keep about $126 million a year for debt repayment. The rating is SELL. A low price to FFO of 4.2 times does not offset rising leverage and falling FFO.")]
E += [HD("Peer financial snapshot, fiscal 2025")]
srows2 = [["Trust", "Revenue ($m)", "Net income ($m)", "Total assets ($m)", "Total debt ($m)", "Equity ($m)"]]
for tk in S.index:
    r = S.loc[tk]
    srows2.append([tk, f"{r['revenue_yf']:,.0f}", f"{r['net_income_yf']:,.0f}", f"{r['ta_2025']:,.0f}", f"{r['total_debt_yf']:,.0f}", f"{r['equity_yf']:,.0f}"])
E += [tbl([cells(r) for r in srows2], [22 * mm] + [29.6 * mm] * 5)]
E += [P("Table. Fiscal 2025 figures from financial data. Choice is the largest trust by assets at $17,913 million and revenue at $1,415 million. CAPREIT revenue of $1,003 million comes almost fully from residential rent, the most defensive rent type in the group in a downturn and the slowest growing in an upturn. Allied net loss of $1,328 million is the largest in the group and reflects office value falls. Granite earns the most net income per dollar of assets in the group. Net income for every trust includes property value changes, so the table is a size and direction check, not a ranking of rent quality. The FFO table earlier in this report is the ranking tool for rent earnings.", SM)]
E += [P("One more comparison matters for income buyers. Distribution growth separates the group. Granite raised its monthly payment from $0.2833 to $0.2958 per unit during the period reviewed. Choice raised its yearly rate from $0.77 to $0.78 from March 2026, its fourth yearly rise in a row by company statements. CAPREIT, RioCan and SmartCentres held rates flat. Allied cut twice, first from $1.80 to $0.72 a year and then to $0.072 a year. A flat rate with a low payout, as at CAPREIT, is safer than a rising rate with a high payout. A rising rate with a moderate payout and growing FFO, as at Granite, is the strongest income pattern in the group.")]
E += [HD("Valuation")]
E += [P(f"Two methods are used. Method one applies a price to FFO multiple. The median price to FFO of the four peers other than Allied is {VAL['peer_median_pffo_exAP']:.2f} times. Allied is left out because its price reflects a distressed office case, not a normal multiple. Applied to CAPREIT annualized FFO of $2.62 per unit, the value is ${VAL['fv_multiple']:.2f}. Method two uses net asset value. CAPREIT reported NAV of $54.38 per unit. Trusts in this group trade below NAV, so a 30 percent discount is applied. That gives ${VAL['fv_nav']:.2f}. The fair value is the average of the two methods, ${VAL['fv']:.2f}. At $31.01 the upside to fair value is 17.6 percent, plus a 5.0 percent yield while the discount closes. That supports a BUY rating, with a buy level below $34.00 to keep a margin of safety.")]
E += [img("valuation_sensitivity.png", 150 * mm)]
E += [P("Figure 4. CAPREIT value at different price to FFO multiples, against the NAV based value and the market price.", SM)]
E += [HD("What a candlestick actually knows: volatility check")]
E += [P("A candlestick shows four prices for a day: open, high, low and close. The standard volatility measure uses only the closes, one number per day. Range estimators use the high and low as well. Five estimators were run on the last 504 trading days for each trust and checked with a Monte Carlo bar simulator at a true volatility of 20 percent. In the simulation with no jumps, the spread of the 20 day estimate was 3.35 vol points for close to close, 1.35 for Parkinson, 1.08 for Garman Klass, 1.31 for Rogers Satchell and 1.13 for Yang Zhang. In plain terms, the high and low carry real information. Garman Klass reaches the same accuracy as close to close in about one tenth of the days. With overnight jumps added, range only estimators miss the jump and stay near 18 percent, close to close rises to a mean of 25.6 percent with a wide spread of 7.76 points, and Yang Zhang captures the jump on average at 24.6 percent but with a wide spread of 6.71 points in short samples. The simulator uses 78 steps per day, which slightly understates the true range, so range estimator means sit near 18 percent against the 20 percent truth. That limit is stated, not hidden.")]
rows = [["Trust", "Close to close", "Parkinson", "Garman Klass", "Rogers Satchell", "Yang Zhang"]]
for tk in S.index: rows.append([tk] + [f"{V.loc[tk, c]:.1f}" for c in rows[0][1:]])
E += [tbl([cells(r) for r in rows], [26 * mm] + [28.8 * mm] * 5)]
E += [P("Table. Annualized volatility in percent, last 504 trading days to 30 October 2026. On real bars, range estimators mostly read a little above close to close, except Allied. Allied close to close volatility of 42.3 percent is inflated by the price collapse and the distribution cut news, which landed as overnight gaps that the daily range does not capture in the same way. CAPREIT volatility sits near 19 to 21 percent on all five measures. Price risk for CAPREIT is normal for the group. The risk in the buy case is debt and rent growth, not wild price moves.", SM)]
E += [img("volatility_estimators.png")]
E += [P("Figure 5. Left: volatility by estimator on real bars. Right: Monte Carlo spread of each estimator over 20 days, with and without overnight jumps.", SM)]
E += [HD("CAPREIT financial history")]
bs_car = pd.read_csv(os.path.join(DATA, "bs_CAR.UN.csv"), index_col=0)
inc_car = pd.read_csv(os.path.join(DATA, "inc_CAR.UN.csv"), index_col=0)
yrs = ["2022-12-31", "2023-12-31", "2024-12-31", "2025-12-31"]
def gv(df, key, y): 
    try: return float(df.loc[key, y]) / 1e6
    except Exception: return float("nan")
hrows = [["Fiscal year", "2022", "2023", "2024", "2025"],
 ["Revenue ($m)", *[f"{gv(inc_car,'Total Revenue',y):,.0f}" for y in yrs]],
 ["Net income ($m)", *[f"{gv(inc_car,'Net Income From Continuing And Discontinued Operation',y):,.0f}" for y in yrs]],
 ["Total assets ($m)", *[f"{gv(bs_car,'Total Assets',y):,.0f}" for y in yrs]],
 ["Total debt ($m)", *[f"{gv(bs_car,'Total Debt',y):,.0f}" for y in yrs]],
 ["Equity ($m)", *[f"{gv(bs_car,'Stockholders Equity',y):,.0f}" for y in yrs]]]
E += [tbl([cells(r) for r in hrows], [44 * mm] + [31.5 * mm] * 4)]
E += [P("Table. CAPREIT history from financial data. Revenue was flat across the four years, between $1,007 million and $1,113 million. Net income swung from a loss of $412 million in 2023 to income of $197 million in 2025. The swings came from property value changes, which is why FFO is used for the operating view. Total debt fell from $7,014 million in 2022 to $5,996 million in 2025, while total assets fell faster, from $17,742 million to $15,132 million. Debt fell in cash terms and leverage ratios still rose, because asset values fell faster than debt. That point matters for the credit view. A trust can repay debt and still look more leveraged if values fall at the same time.", SM)]
E += [P("Units outstanding fell from about 169 million in 2022 to about 154 million in 2025 in the financial data, and the diluted weighted average was about 155 million in the second quarter of 2026. Buybacks at prices far below NAV lift NAV per unit and FFO per unit for remaining holders. Buybacks used $71 million in the first half of 2026 and about $1,000 million since 2022, by company statements. The trade off is cash used for buybacks cannot also repay debt. With leverage rising, the balance between the two uses of cash is a fair question for management.")]
E += [HD("Distribution record and cover")]
E += [P("CAPREIT pays $0.12917 per unit each month, or $1.55 a year. The rate has been held while FFO per unit was flat. Cover is sound. The FFO payout ratio was 59.2 percent in the quarter and 62.0 percent for the first half. In plain terms, about 59 cents of each dollar of FFO was paid out and about 41 cents was kept. No peer keeps as much. Granite pays out 70 percent of adjusted FFO. Choice pays 73.2 percent of FFO. RioCan guides to the low 70 percent range. SmartCentres pays 86.7 percent of adjusted FFO. Allied paid 75 percent of a falling FFO at its old rate and then cut the payment by 90 percent. On distribution safety alone, CAPREIT ranks first in the group.")]
E += [HD("Valuation sensitivity in numbers")]
srows = [["Price to FFO applied", "8x", "10x", "12x", "13.32x (peer median)", "15x"]]
srows.append(["Value per unit ($)", "20.93", "26.16", "31.39", "34.84", "39.24"])
srows.append(["Against price of $31.01", "Below price", "Below price", "Near price", "12 percent above", "27 percent above"])
E += [tbl([cells(r) for r in srows], [44 * mm] + [25.2 * mm] * 5)]
E += [P("Table. Value from annualized FFO of $2.62 per unit at set multiples. The NAV method gives $38.07 at a 30 percent discount and $43.50 at a 20 percent discount. The blended fair value of $36.45 does not need a full return to NAV. It needs the market multiple to move part way toward peers, or the NAV discount to narrow part way. If FFO per unit falls 10 percent and the multiple stays at 11.9 times, value falls to about $28.10, below the current price. That is the downside case in one line.", SM)]
E += [HD("Volatility desk notes, by estimator")]
E += [P("Close to close uses one return per day and throws away the high and low. Parkinson uses the high and low only and assumes price moves without jumps or drift. Garman Klass uses all four prices and is the most efficient of the five in the clean simulation. Rogers Satchell allows for drift in price during the day. Yang Zhang adds the overnight gap between the last close and the next open, which the other range estimators miss. The wick check in the notebook measures how much of each day range sits above the higher of open and close. For these six trusts the average upper wick share was near 0.30, and wide range days with a small close move were rare, under 2.4 percent of days for every trust. Quiet bars are why the desk rule in the notebook selects Garman Klass for all six names on the last 504 days, with Yang Zhang kept for event periods such as results days and the Allied distribution cut, when overnight gaps carried the news.")]
mrows = [["Estimator", "Mean, no jumps (%)", "Spread, no jumps", "Mean, with jumps (%)", "Spread, with jumps"]]
for name in ["Close to close", "Parkinson", "Garman Klass", "Rogers Satchell", "Yang Zhang"]:
    mrows.append([name, f"{MC.loc[name,'clean_mean']:.1f}", f"{MC.loc[name,'clean_sd']:.2f}", f"{MC.loc[name,'jump_mean']:.1f}", f"{MC.loc[name,'jump_sd']:.2f}"])
E += [tbl([cells(r) for r in mrows], [34 * mm, 34 * mm, 34 * mm, 34 * mm, 34 * mm])]
E += [P("Table. Monte Carlo results at true volatility of 20 percent, 20 day samples, 300 trials. Spread is the standard deviation of the estimate across trials, in vol points. Lower spread means the same accuracy in fewer days. The 200 day precision benchmark from the project material works the same way in reverse: a range estimator that needs 20 days tells the desk about as much as a close to close estimator given roughly 120 to 190 days, based on the spreads above.", SM)]
E += [HD("The second quarter in detail")]
E += [P("Operating revenue was about $246.4 million in the quarter. Canadian same property revenue rose about 0.8 percent to about $229.7 million. Net operating income rose 0.9 percent to about $152.1 million on the same property Canadian view used in results coverage, and the margin held at 66.2 percent. The margin is the share of rent left after property running costs such as tax, utilities and repairs. A margin in the mid 60 percent range is normal for large apartment landlords and leaves room for interest and head office costs, which sit below this line.")]
E += [P("Rent detail shows where growth slowed. Total rent change on turnovers and renewals was a weighted 1.1 percent in the quarter, against 3.8 percent a year earlier. Renewals rose 2.3 percent. Turnover rents fell 1.2 percent. In plain terms, tenants who stayed paid more, while new tenants signed at lower rents than the tenants who left had paid at the end of their leases. That pattern appears when new apartment supply opens nearby and landlords compete for new tenants. It reverses when supply slows. Building permits and starts data for Toronto and Vancouver are the outside figures to watch alongside trust results.")]
E += [P("Portfolio change also cut reported income. The trust completed about $66 million of acquisitions and dispositions in Canada in the first half, sold about $145 million of property in Europe, and paid $99 million to take its European residential vehicle private so the remaining European assets can be sold with fewer limits. Sold properties stop paying rent at once, while the cash from sales cuts debt or funds buybacks over time. That timing gap explains part of the FFO fall. Judging the sales needs the price achieved against book value, which results releases give in total but not building by building.")]
E += [P("Capital return ran beside the sales. Buybacks used $71 million in the first half at an average price near $36 in coverage of the program, below NAV of $54.38. Each unit bought back below NAV raises NAV per unit for holders who stay. The same cash could have cut debt instead. Management chose buybacks while leverage rose. Both choices can be defended. Buybacks win if the discount is the bigger problem. Debt repayment wins if rates stay high. The third quarter financing update will show which cost is rising faster.")]
E += [HD("Questions for the next results")]
E += [P("Five checks decide whether the buy case strengthens or weakens at the third quarter release. One, does net debt to earnings stop rising. Two, do turnover rents stop falling. Three, does occupancy hold at or above 97 percent after the summer leasing season. Four, at what rate and term is the remaining 2026 mortgage financing agreed, against the 3.83 percent first half average. Five, does buyback spending slow while leverage is above 9.5 times. A release that answers yes to three or more supports holding the buy. A release that fails the debt check and the rent check at once supports cutting the fair value, because both the earnings line and the balance sheet line would be moving the wrong way.")]
E += [HD("Risks")]
E += [P("Debt cost risk. CAPREIT net debt to earnings rose from 9.0 to 9.9 times in a year. About $1.2 to $1.3 billion of mortgage financing is planned for 2026 at rates above the current average mortgage rate of 3.35 percent. Each refinancing at a higher rate cuts FFO.")]
E += [P("Rent growth risk. Turnover rents fell in the quarter. New supply of apartments in major cities and weaker population growth can hold rents down. Occupancy has little room to rise from 97.5 percent.")]
E += [P("Value risk. Property values fell on paper in the first half of 2026, which lifted the debt to gross book value ratio to 41.2 percent. Further falls would lift leverage ratios without any new borrowing.")]
E += [P("Policy risk. Rent rules in Ontario and other provinces limit rent rises on many suites. Rule changes can cap the main growth lever.")]
E += [P("Rate risk. Trust prices fall when long term interest rates rise, even if rent is steady, because buyers demand a higher yield.")]
E += [HD("Price history in numbers")]
closes_all = pd.read_csv(os.path.join(DATA, "prices_combined_close.csv"), parse_dates=["Date"], index_col="Date")
if getattr(closes_all.index, "tz", None) is not None:
    closes_all.index = closes_all.index.tz_localize(None)
def ret(tk, days):
    s = closes_all[tk].dropna(); return (s.iloc[-1] / s.iloc[-days - 1] - 1) * 100 if len(s) > days else float("nan")
rrows = [["Trust", "Price ($)", "1 year (%)", "3 year (%)", "5 year (%)", "High in period ($)"]]
for tk in S.index:
    s = closes_all[tk].dropna()
    rrows.append([tk, f"{S.loc[tk,'price']:.2f}", f"{ret(tk,252):.1f}", f"{ret(tk,756):.1f}", f"{ret(tk,1260):.1f}", f"{s.max():.2f}"])
E += [tbl([cells(r) for r in rrows], [24 * mm] + [29.2 * mm] * 5)]
E += [P("Table. Price returns to 30 October 2026 from Yahoo Finance daily closes. CAPREIT fell over one, three and five years on price alone, before distributions. The fall created the discount the buy case rests on. It also warns that the market has marked down apartment rents and values for a long period, not one bad quarter. Allied lost the most over every window. Granite is the only trust with a five year price gain of size. Distributions add roughly 4 to 7 percent a year to these price returns for holders who kept the cash, which is why total return, not price alone, is the fair test for income trusts.", SM)]
E += [HD("Scenarios for CAPREIT")]
scrows = [["Case", "FFO per unit, annualized ($)", "Multiple (times)", "Value ($)", "What has to happen"],
 ["Bear", "2.35", "10.0", "23.54", "FFO falls 10 percent on higher interest and flat rents, market stays cautious"],
 ["Base", "2.62", "13.32", "34.84", "FFO holds, multiple moves to the peer median"],
 ["Bull", "2.75", "14.5", "39.88", "FFO grows 5 percent on rent recovery and buybacks, discount narrows"]]
E += [tbl([cells(r) for r in scrows], [16 * mm, 36 * mm, 24 * mm, 20 * mm, 74 * mm])]
E += [P("The bear case sits 24 percent below the price. The base case sits 12 percent above on the multiple method alone, and the blended fair value of $36.45 sits between base and bull. The spread between bear and bull is wide because both earnings and the multiple can move against the holder at once when rates rise. Position size should respect that spread. The buy rating is a value rating, not a claim that the price will rise soon. No date is given for the discount to close.", SM)]
E += [HD("Conclusion")]
E += [P("CAPREIT is rated BUY with fair value of $36.45 against a price of $31.01 at 30 October 2026. The portfolio is full, the payout is the safest in the group at 59.2 percent of FFO, and the 43.0 percent discount to NAV is wider than the operating results justify. Debt is rising and must be watched each quarter. If net debt to earnings passes 10.5 times or occupancy falls below 96 percent, the buy case should be reviewed. Among peers, Granite is the quality hold, RioCan and Choice are fair value holds, SmartCentres is an income hold, and Allied is a sell until leverage falls.")]
E += [P("Sources and limits. Filing figures are from Q2 2026 issuer releases and reports, listed in full in the Sources sheet of the workbook. Prices are Yahoo Finance closes to 30 October 2026. Figures that could not be verified are marked n/a in the workbook and are not estimated. This report is research, not personal financial advice.", SM)]

doc = SimpleDocTemplate(os.path.join(REP, "CAPREIT_Equity_Research_Report.pdf"), pagesize=A4,
                        leftMargin=15 * mm, rightMargin=15 * mm, topMargin=14 * mm, bottomMargin=14 * mm,
                        title="CAPREIT Equity Research Report", author="Munzeleen Sarwar")
doc.build(E, onFirstPage=footer, onLaterPages=footer)

# ================= CREDIT REPORT =================
C = []
C += [P("CAPREIT and Peer REITs Credit Risk Report", TITLE), P("Munzeleen Sarwar", SUB),
      P(f"Price and filing date basis: filings at 30 June 2026, prices at {PDATE}. Currency: Canadian dollars.", SUB), Spacer(1, 4)]
C += [HD("Summary and ranking")]
C += [P("<b>Granite is the strongest credit. Allied is the weakest by a wide margin. CAPREIT ranks fourth of six.</b> CAPREIT has good interest coverage at 3.3 times and the lowest payout in the group, but leverage is high at 9.9 times earnings and rising. That mix places CAPREIT behind Granite, Choice and RioCan, and ahead of SmartCentres and Allied.")]
rank_rows = [["Rank", "Trust", "Debt to earnings (times)", "Coverage (times)", "Main reason"]]
rank_data = [("1", "GRT.UN", "6.6", "n/a", "Lowest leverage, debt falling, payout 70 percent of adjusted FFO"),
             ("2", "CHP.UN", "7.0", "3.2", "Long 6.1 year average term, grocery anchored rent, large unencumbered pool"),
             ("3", "REI.UN", "8.81", "n/a", "Leverage inside its 8 to 9 times target range, record occupancy, asset sales funding debt cuts"),
             ("4", "CAR.UN", "9.9", "3.3", "Best coverage of the ranked group but leverage rising for a full year"),
             ("5", "SRU.UN", "9.8", "2.5", "High payout near 90 percent of adjusted FFO and short 2.9 year average term"),
             ("6", "AP.UN", "12.0", "2.0", "Highest leverage, lowest occupancy, distribution cut by 90 percent")]
for r in rank_data: rank_rows.append([r[0], f"{S.loc[r[1],'name']} ({r[1]})", r[2], r[3], r[4]])
C += [tbl([cells(r) for r in rank_rows], [12 * mm, 42 * mm, 30 * mm, 22 * mm, 64 * mm])]
C += [P("Coverage is n/a for Granite and RioCan because no interest coverage figure could be verified from a public source reviewed for this package. Their ranks rest on leverage, payout, liquidity and maturity facts that were verified. No coverage figure was estimated for them.", SM)]
C += [img("credit_ranking.png", 150 * mm)]
C += [P("Figure 1. Credit ranking, 1 is strongest, 6 is weakest.", SM)]
C += [HD("How to read the ratios")]
C += [P("Debt to gross book value compares total debt with the value of the property portfolio. Lower means more of the portfolio is owned outright. Debt to earnings compares debt with yearly operating earnings before interest and tax items. Lower means fewer years of earnings are needed to repay debt. Interest coverage divides operating earnings by the interest bill. Higher means more room before interest cannot be paid. The payout ratio shows how much cash earnings are paid to unitholders. Lower leaves more cash to repay debt. Average term shows how soon debt must be refinanced on average. Longer is safer. Liquidity is cash plus unused credit lines that can be drawn at short notice.")]
C += [HD("Leverage and coverage")]
rows = [["Trust", "Debt ratio (%)", "Debt to earnings (x)", "Interest coverage (x)", "Debt service cover (x)", "Payout (%)"]]
for tk in ["GRT.UN", "CHP.UN", "REI.UN", "CAR.UN", "SRU.UN", "AP.UN"]:
    r = S.loc[tk]
    rows.append([tk, f1(r["debt_gbv"]), f2(r["lev"]), f2(r["cov"]), f2(r["dsc"]), f1(r["payout_ffo"])])
C += [tbl([cells(r) for r in rows], [22 * mm, 26 * mm, 32 * mm, 32 * mm, 32 * mm, 26 * mm])]
C += [P("Notes on the debt ratio column. The trusts do not all use the same label. CAPREIT shows total debt to gross book value, 41.2 percent. Granite shows its net leverage ratio, 32 percent. Choice shows adjusted debt to total assets, 40.4 percent. SmartCentres shows debt to aggregate assets, 45.0 percent. Allied shows its total indebtedness ratio, 49.8 percent. RioCan did not have a verified figure in the sources reviewed, so the cell is n/a in the workbook. Payout for RioCan, CAPREIT and Choice is against FFO. Payout for Granite and SmartCentres is against adjusted FFO as those trusts report it. Choice interest coverage of 3.2 times is at 31 December 2025. Its debt service coverage at June 2026 was 3.0 times.", SM)]
C += [img("leverage_coverage.png", 145 * mm)]
C += [P("Figure 2. Leverage against coverage for the four trusts with verified coverage. The safe corner is top left: low leverage, high coverage. Allied sits in the risky corner. CAPREIT has the best coverage but high leverage.", SM)]
C += [P("Granite debt fell from $3,422 million at the end of 2025 to $3,201 million at June 2026, and its properties were valued at $9,603 million. Choice held adjusted debt of $7,600 million against a large unencumbered pool of $14,100 million. RioCan repaid a $500 million debenture in the period, lifted unsecured debt to about 70 percent of its debt, and held an unencumbered pool of about $9,700 million. CAPREIT debt to gross book value rose from 38.5 to 41.2 percent in a year, mainly because property values fell. SmartCentres debt to assets rose from 44.4 to 45.0 percent. Allied total debt was about $4,080 million at June 2026, down about $485 million year over year only because properties were sold.")]
C += [HD("Maturity and rate risk")]
C += [P("Choice has the longest average term at 6.1 years at an average rate of 4.29 percent. That spacing lowers refinancing risk. CAPREIT average mortgage term was 4.2 years at an average rate of 3.35 percent. The low current rate helps coverage now and hurts later, because new financing was being agreed near 3.83 percent in the first half of 2026. SmartCentres has the shortest average term at 2.9 years and 88 percent of debt at fixed rates, so 12 percent moves with market rates at once and the rest reprices soon at renewal. Verified average term and fixed share figures were not available for Granite, RioCan and Allied in the sources reviewed. Those cells are n/a in the workbook and no figure was assumed for the ranking.")]
C += [P("Liquidity at June 2026 was about $1,200 million for Granite, about $700 million for RioCan, $715 million for SmartCentres (or $965 million including an accordion option), and $180 million of unused facility capacity plus $35 million of cash for CAPREIT. CAPREIT liquidity is the thinnest of the top five on this measure, which supports its fourth place rank. Allied liquidity depends on completing property sales. It had $321 million of sales secured against a $500 million target at the second quarter, and later lifted the sales plan.")]
C += [HD("Stress tests")]
C += [P("Three tests were run for every trust. Test one lifts interest rates by 200 basis points, that is 2 full percent, on the share of debt that moves with market rates. Where the variable share was not disclosed, 20 percent of debt is assumed to reprice within a year, and that assumption is stated here and in the workbook. Only SmartCentres disclosed its share, 12 percent variable. Test two cuts operating earnings by 10 percent. Test three cuts operating earnings by 20 percent and adds the rate rise. Under an earnings cut, debt to earnings rises because the same debt is carried by lower earnings, and coverage falls in direct proportion.")]
rows = [["Trust", "Debt to earnings, base (x)", "After 10% earnings cut (x)", "After 20% cut (x)", "Coverage, base (x)", "Coverage, rate rise only (x)", "Coverage, combined test (x)"]]
for tk in ["GRT.UN", "CHP.UN", "REI.UN", "CAR.UN", "SRU.UN", "AP.UN"]:
    r = ST.loc[tk]
    rows.append([tk, f2(r["lev_base"]), f2(r["lev_noi_down10"]), f2(r["lev_noi_down20"]), f2(r["cov_base"]), f2(r["cov_rate_shock"]), f2(r["cov_combined"])])
C += [tbl([cells(r) for r in rows], [20 * mm, 28 * mm, 28 * mm, 24 * mm, 24 * mm, 24 * mm, 22 * mm])]
C += [P("Results in plain terms. Granite stays below 8.3 times even after a 20 percent earnings cut. Choice stays below 8.8 times. RioCan reaches 11.0 times. CAPREIT reaches 12.4 times and its coverage falls from 3.3 to 2.4 times in the combined test. SmartCentres coverage falls from 2.5 to 1.9 times. Allied reaches 15.0 times with coverage of 1.5 times, a level where interest and running costs leave almost no room for upkeep spending or surprises. The stress order matches the rank order, which supports the ranking.", SM)]
C += [HD("Safest and weakest credit")]
C += [P("<b>Safest: Granite.</b> Lowest leverage at 6.6 times, debt falling in cash terms, 98.0 percent occupancy, a moderate payout, and about $1,200 million of liquidity. Its main credit watch item is tenant concentration. Magna accounts for about 26 percent of annualized revenue, so one tenant matters more than at any peer.")]
C += [P("<b>Weakest: Allied.</b> Leverage of 12.0 times at June 2026 rose to 12.5 times at September 2026. Coverage is 2.0 times. Occupancy is 84.4 percent in a weak office market. The 90 percent distribution cut from November 2026 confirms that cash must be kept for lenders first. Asset sales are the repayment plan, and sale prices in a weak office market are not certain.")]
C += [P("<b>CAPREIT in the middle.</b> Coverage of 3.3 times is the best verified figure in the group and the payout of 59.2 percent is the lowest. Those two facts protect lenders. Leverage of 9.9 times, rising for four quarters, and thin facility headroom hold the rank at fourth. Two quarters of flat or falling leverage would support a move to third. A rise past 10.5 times would support a move to fifth.")]
C += [HD("Credit profile: Granite")]
C += [P("Leverage is 6.6 times and the net leverage ratio is 32 percent, the lowest in the group on both counts. Debt fell by about $221 million in the first half of 2026. Occupancy of 98.0 percent and FFO growth of 12.2 percent support earnings. Liquidity of about $1,200 million is the largest in the group next to Choice. The watch item is tenant concentration, with Magna at about 26 percent of annualized revenue. A loss or rent cut at that one tenant would hit earnings more than at peers. Even so, the starting leverage is low enough to absorb a shock, as the stress table shows.")]
C += [HD("Credit profile: Choice")]
C += [P("Leverage is 7.0 times with debt service coverage of 3.0 times and interest coverage of 3.2 times at the end of 2025. The average term of 6.1 years is the longest in the group, which spreads refinancing risk well. Rent is anchored by Loblaw grocery stores, a stable tenant base. The unencumbered pool of $14,100 million gives lenders a clear claim order and gives the trust borrowing options. The watch item is the First Capital purchase. Company guidance given with the deal puts debt near 8.5 times at closing, falling to the low 8 times range after. Delivery on that fall decides whether Choice keeps second place.")]
C += [HD("Credit profile: RioCan")]
C += [P("Leverage is 8.81 times on the trust measure, inside its own target range of 8 to 9 times. Occupancy of 98.8 percent and four straight quarters of same property income growth above 4 percent support earnings. Asset sales from the residential arm reached about $1,260 million sold or agreed, close to the $1,300 million target, and a $500 million debenture was repaid. Liquidity was about $700 million with an unencumbered pool of about $9,700 million. The watch items are the lack of a verified interest coverage figure in the sources reviewed, which limits checks, and retail tenant health in a slow consumer economy.")]
C += [HD("Credit profile: CAPREIT")]
C += [P("Leverage is 9.9 times, up from 9.0 times a year earlier and 9.6 times at the end of 2025. The direction is wrong even though the level is not extreme for a residential trust. Coverage of 3.3 times is the best verified figure in the group, helped by an average mortgage rate of only 3.35 percent. That rate will rise as mortgages renew. Debt service coverage of 1.8 times is thinner than the interest figure suggests, because it includes scheduled principal. The payout of 59.2 percent is the lowest in the group and is a real credit strength. Liquidity is the weak point, at $180 million of facility room plus $35 million of cash. The trust also owns a hard to sell asset in a soft rental market: empty suites cannot be filled much past 97.5 percent occupancy, so earnings growth must come from rent, which slowed in the quarter.")]
C += [HD("Credit profile: SmartCentres")]
C += [P("Leverage is 9.8 times and coverage is 2.5 times. Debt to assets of 45.0 percent rose in the half year. The average term of 2.9 years is the shortest in the group, so a large share of debt reprices soon even though 88 percent is fixed today. The payout takes 86.7 percent of adjusted FFO in the quarter and 90.5 percent over twelve months, leaving little cash to repay debt from income. Occupancy of 98.1 percent and Walmart anchored centres support rent. Development spending is the swing factor. Large mixed use projects tie up cash for years before rent starts, and lenders carry that timing risk.")]
C += [HD("Credit profile: Allied")]
C += [P("Leverage is 12.0 times at June 2026 and 12.5 times at September 2026. Coverage is 2.0 times. The indebtedness ratio of 49.8 percent sits below the 60 percent covenant limit stated in coverage of the filing, so no breach is reported, but the room is shrinking as values fall. Occupancy of 84.4 percent reflects a weak office market, not one bad tenant. FFO per unit fell from $0.24 in the second quarter to $0.194 in the third. The distribution cut of 90 percent from November 2026 keeps about $126 million a year for debt repayment and confirms lenders rank ahead of unitholders in cash order. The plan rests on selling $750 million to $1,500 million more property in a weak market. Sale delays or low prices are the main default path, not a sudden rent stop.")]
C += [HD("CAPREIT leverage trend")]
trows = [["Measure", "30 Jun 2025", "31 Dec 2025", "30 Jun 2026", "Direction"],
 ["Total debt to gross book value (%)", "38.5", "39.3", "41.2", "Rising"],
 ["Net debt to adjusted earnings (times)", "9.0", "9.6", "9.9", "Rising"],
 ["Interest coverage (times)", "3.4", "3.4", "3.3", "Falling slowly"],
 ["Debt service coverage (times)", "2.0", "1.9", "1.8", "Falling"]]
C += [tbl([cells(r) for r in trows], [62 * mm, 27 * mm, 27 * mm, 27 * mm, 27 * mm])]
C += [P("Table. CAPREIT credit trend from its own results releases. All four measures moved the wrong way over one year. None has reached a danger level. The pattern is the concern. Leverage that rises in a flat rent year will rise faster in a weak rent year, because the same interest bill meets lower earnings. The trend, not the level, is why CAPREIT ranks below RioCan despite better coverage.", SM)]
C += [HD("Refinancing terms in one table")]
mrows = [["Trust", "Average term (years)", "Average rate (%)", "Variable share (%)", "Liquidity ($m)"],
 ["CAPREIT", "4.2", "3.35", "n/a, 20 assumed in stress test", "180 facility room plus 35 cash"],
 ["RioCan", "n/a", "n/a", "n/a", "About 700"],
 ["Granite", "n/a", "n/a", "n/a", "About 1,200"],
 ["Allied", "n/a", "n/a", "n/a", "Depends on asset sales"],
 ["Choice", "6.1", "4.29", "n/a, 20 assumed in stress test", "About 1,500 at Dec 2025"],
 ["SmartCentres", "2.9", "4.00", "12 (88 percent fixed)", "715, or 965 with accordion"]]
C += [tbl([cells(r) for r in mrows], [28 * mm, 30 * mm, 26 * mm, 42 * mm, 44 * mm])]
C += [P("Cells marked n/a were not verified from a public source reviewed for this package. Most trusts disclose full maturity tables in their quarterly reports. The gaps here are a limit of the sources reviewed, stated openly rather than filled with estimates. The two facts that matter most are still clear. Choice has the longest term and the most time before refinancing. SmartCentres has the shortest term and the soonest repricing, even with most debt fixed today.", SM)]
C += [HD("What would change the ranks")]
C += [P("Granite drops if leverage rises past 8 times or the Magna share of rent rises further. Choice drops below RioCan if debt is still above 8.5 times two quarters after the First Capital close. RioCan rises if leverage falls to the low 8 times range with sales complete. CAPREIT rises to third if leverage falls for two quarters, and drops to fifth if leverage passes 10.5 times or coverage falls below 3.0 times. SmartCentres rises if the average term passes 4 years and the payout falls below 85 percent of adjusted FFO. Allied stays sixth until leverage falls below 10 times, which needs both sales and stable values.")]
C += [HD("Method note")]
C += [P("Ranks use verified filing figures only. Where trusts use different labels for close measures, the label each trust uses is kept and stated in the notes, rather than forcing one label onto all six. Earnings in the leverage ratios are each trust own adjusted earnings measure, so small gaps between trusts should not be over read. Gaps of 2 times or more are treated as real. The stress tests use one shared set of shocks so the trusts can be compared on the same terms. The rate shock assumption is the only figure in this report that is not taken from a filing, and it is flagged wherever it is used.")]
C += [HD("Conclusion")]
C += [P("Credit order, strongest to weakest: Granite, Choice, RioCan, CAPREIT, SmartCentres, Allied. The order follows leverage first, then coverage, payout, maturity and liquidity. No trust in the group shows an immediate payment problem. The gap between the top three and the bottom two is wide. Allied needs asset sales to work. SmartCentres needs payout restraint and term extension. CAPREIT needs to stop leverage rising. Granite and Choice need no repair, only steady execution, with Choice watched for the added debt from the First Capital purchase due to close in the fourth quarter of 2026.")]
C += [P("Sources and limits. Filing figures are from Q2 2026 issuer releases and reports, listed in full in the Sources sheet of the workbook. Figures that could not be verified are marked n/a and were not estimated, apart from the stated 20 percent repricing assumption in the rate stress test. This report is research, not personal financial advice.", SM)]
doc2 = SimpleDocTemplate(os.path.join(REP, "CAPREIT_Credit_Risk_Report.pdf"), pagesize=A4,
                         leftMargin=15 * mm, rightMargin=15 * mm, topMargin=14 * mm, bottomMargin=14 * mm,
                         title="CAPREIT Credit Risk Report", author="Munzeleen Sarwar")
doc2.build(C, onFirstPage=footer, onLaterPages=footer)
print("reports built")
