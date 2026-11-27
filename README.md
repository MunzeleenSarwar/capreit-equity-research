# CAPREIT (TSX: CAR.UN) Equity Research, Credit Risk and Ratio Analysis

A full research package on Canadian Apartment Properties REIT (CAPREIT), compared with five other large TSX real estate trusts: RioCan REIT (REI.UN), Granite REIT (GRT.UN), Allied Properties REIT (AP.UN), Choice Properties REIT (CHP.UN) and SmartCentres REIT (SRU.UN). The package includes an equity research report, a credit risk report, an Excel workbook, an executed notebook, and a volatility study based on the candlestick volatility project, What a Candlestick Actually Knows.

Price date used everywhere: **30 October 2026** (close). Filing figures: **Q2 2026**, the three months ended 30 June 2026, unless stated. Currency: Canadian dollars.

## Conclusion

**CAPREIT: BUY. Fair value $36.45 per unit against a price of $31.01.**

The price sits 17.6 percent below fair value and 43.0 percent below the reported net asset value of $54.38 per unit. Occupancy is high at 97.5 percent, the FFO payout ratio of 59.2 percent is the lowest in the group, and interest coverage is 3.3 times. The watch item is debt: net debt was 9.9 times adjusted earnings and rising, and debt to gross book value was 41.2 percent.

| Trust | Price ($) | Rating | Condition | Credit rank |
|---|---|---|---|---|
| CAPREIT (CAR.UN) | 31.01 | BUY | Buy below 34.00 | 4 of 6 |
| Granite REIT (GRT.UN) | 83.70 | HOLD | Buy below 78.00 | 1 of 6 |
| Choice Properties REIT (CHP.UN) | 14.74 | HOLD | Buy below 13.50 | 2 of 6 |
| RioCan REIT (REI.UN) | 21.16 | HOLD | Buy below 19.50 | 3 of 6 |
| SmartCentres REIT (SRU.UN) | 27.00 | HOLD | Buy below 25.00 | 5 of 6 |
| Allied Properties REIT (AP.UN) | 4.03 | SELL | Avoid until debt to EBITDA is below 10 times | 6 of 6 |

Credit ranking, strongest to weakest: **Granite, Choice, RioCan, CAPREIT, SmartCentres, Allied.**

## Headline numbers (Q2 2026)

| Measure | CAPREIT | Group note |
|---|---|---|
| FFO per unit | $0.654 for the quarter, $2.62 annualized | Granite grew fastest, up 12.2 percent year over year |
| Occupancy | 97.5% | Group range 84.4% (Allied) to 98.8% (RioCan) |
| Debt to gross book value | 41.2% | Labels differ by trust, see workbook notes |
| Net debt to earnings | 9.9 times | Group range 6.6 (Granite) to 12.0 (Allied) |
| Interest coverage | 3.3 times | Best verified figure in the group |
| Distribution | $1.55 a year, 5.0% yield at $31.01 | Payout 59.2% of FFO, lowest in the group |
| Price to FFO | 11.9 times | Peer median without Allied: 13.32 times |
| NAV per unit | $54.38 | Price is a 43.0% discount |

## The utility terms, in plain words

The brief asked for rate base growth, rate base CAGR and regulated ROE. Those are utility measures. A rate base is the value of infrastructure a regulator allows a utility to earn a return on, and regulated ROE is the profit level the regulator allows on that base. **A REIT has no rate base and no allowed return.** This package states the utility definitions in full in the reports, then uses the REIT equivalents and labels them as equivalents: total assets growth of minus 14.7 percent for CAPREIT from fiscal 2022 to 2025 (CAGR minus 5.2 percent a year), and reported ROE of 2.2 percent for fiscal 2025 (net income divided by average equity, including property value changes).

## Volatility study

Five volatility estimators (close to close, Parkinson, Garman Klass, Rogers Satchell, Yang Zhang) were built with a Monte Carlo bar simulator and run on real OHLC bars for all six trusts. In the simulation at 20 percent true volatility, the 20 day estimate spread was 3.35 vol points for close to close against 1.08 for Garman Klass, so the range estimators reach the same accuracy in about one tenth of the days. With overnight jumps added, range only estimators miss the jump and stay near 18 percent, while Yang Zhang captures it on average but with a wide spread in short samples. On real bars, CAPREIT volatility reads 19 to 21 percent on all five measures. Allied close to close volatility of 42.3 percent against range estimates near 30 percent shows its bad news landed overnight.

## Files

- `reports/CAPREIT_Equity_Research_Report.pdf` - equity research report, 8 pages
- `reports/CAPREIT_Credit_Risk_Report.pdf` - credit risk report, 5 pages
- `reports/CAPREIT_REIT_Analysis.xlsx` - workbook, 8 sheets: Summary and Calls, Peer Comparison, Ratio Analysis, CAPREIT Financials, Credit Risk, Stress Tests, Valuation, Sources
- `capreit_analysis.ipynb` - executed notebook, outputs embedded, runs the full analysis from the saved data
- `charts/` - 7 charts used in the reports: price history, occupancy comparison, FFO comparison, leverage against coverage, credit ranking, valuation sensitivity, volatility estimators
- `data/` - price history per trust (prices CSV files), balance sheet and income files per trust, combined closes, analysis summary, stress tests, volatility estimates, Monte Carlo efficiency results, valuation inputs, and sources.csv with the source and period for every filing figure (83 rows)
- `scripts/` - fetch_data.py, analysis.py, volatility.py, make_sources_charts.py, build_reports.py, build_workbook.py, build_notebook.py

## Methods

- Prices and annual financial data: Yahoo Finance via yfinance, tickers with the .TO suffix, five years of daily prices to 30 October 2026.
- Filing figures: taken one by one from Q2 2026 issuer releases and reports found in public search. Every figure is listed in data/sources.csv and the workbook Sources sheet with its source and period.
- Price to FFO uses annualized FFO, defined as the Q2 2026 quarter figure times four, for all six trusts on the same basis. RioCan FFO is core FFO as the trust reports it.
- CAPREIT fair value is the average of two methods: peer median price to FFO of 13.32 times (four peers, Allied left out as a distressed case) applied to annualized FFO, giving $34.84, and verified NAV of $54.38 at a 30 percent discount, giving $38.07.
- Stress tests: rates up 200 basis points on the variable share of debt, earnings down 10 percent, and earnings down 20 percent with the rate rise. Stressed leverage equals base leverage divided by the earnings left. Stressed coverage equals base coverage times the earnings left, adjusted for the higher interest bill in the rate tests.
- Volatility: estimators follow the standard formulas. The simulator builds each day from 78 steps of a random walk and cuts a continuous path into daily bars. Monte Carlo runs use 300 trials of 20 day samples at 20 percent true volatility, with and without overnight jumps on 10 percent of days.

## Limits

- Figures that could not be verified from a public source are marked n/a and were not estimated. The gaps are: interest coverage for Granite and RioCan, NAV per unit for Granite, Allied and SmartCentres, CAPREIT AFFO per unit, and average debt term and fixed rate share for Granite, RioCan and Allied. RioCan NAV of $22.50 is a Scotia Capital analyst estimate, labelled as such wherever it appears.
- The one assumed figure in the package is the stress test repricing share: 20 percent of debt repricing within a year where the trust did not disclose a variable share. Only SmartCentres disclosed its share, 12 percent. The assumption is stated in the reports, the workbook and the notebook.
- Trusts use different labels for close debt ratios and different adjusted earnings measures. Labels are kept as each trust reports them and the difference is flagged, so small gaps between trusts should not be over read.
- Allied figures are Q2 2026 for consistency. Its third quarter results on 28 October 2026 showed FFO per unit of $0.194, leverage of 12.5 times and a 90 percent distribution cut to $0.072 a year from November 2026. These later figures are flagged in the reports and workbook wherever the Q2 figures are used.
- The bar simulator uses 78 steps per day. A stepped path understates the true high and low, so range estimator means in the simulation sit near 18 percent against the 20 percent truth. This is a known limit of the method and is stated in the reports.
- This package is research for study and portfolio learning. It is not personal financial advice.

## Resume bullets

- Built a full equity research and credit risk package on CAPREIT (TSX: CAR.UN) and five peer REITs, with an 8 page equity report (BUY, fair value $36.45 against a $31.01 price at 30 October 2026), a 5 page credit report ranking all six trusts, an 8 sheet Excel workbook and an executed Python notebook, with every filing figure tied to a named source
- Calculated ratio analysis across six REITs from verified Q2 2026 filings and five years of price and financial data, covering FFO per unit, occupancy, payout ratios, price to FFO, dividend yield, return on equity, and the REIT equivalent of rate base growth using total assets CAGR
- Ran credit stress tests on all six REITs (rates up 200 basis points, earnings down 10 and 20 percent), showing stressed leverage and coverage, and ranked the group from Granite strongest to Allied weakest with stated reasons and rank change triggers
- Valued CAPREIT with two methods, a peer median price to FFO multiple ($34.84) and reported NAV at a 30 percent discount ($38.07), and cross checked every headline number across the reports, workbook, notebook and README
- Built a candlestick volatility toolkit with a Monte Carlo bar simulator and five range estimators (Parkinson, Garman Klass, Rogers Satchell, Yang Zhang, close to close), measured estimator efficiency with and without overnight jumps, and applied it to real OHLC data for all six trusts

## Interview talking points

- Why FFO, not net income, is the earnings line for a REIT: net income for these trusts swings by hundreds of millions on property value changes that are not cash, so CAPREIT can report a $64.0 million quarterly net loss while FFO per unit moves only 1.1 percent. The walk from net income to FFO, and why the payout ratio is read against FFO and adjusted FFO, is set out in the ratio section.
- Why CAPREIT ranks only fourth on credit despite the best coverage in the group: coverage of 3.3 times is strong today because the average mortgage rate is only 3.35 percent, but leverage rose from 9.0 to 9.9 times in a year while values fell, liquidity is thin, and each refinancing resets the rate higher. Direction and refinancing terms matter as much as the current coverage level.
- What a candlestick knows that a close does not: in the Monte Carlo test, a Garman Klass estimate from 20 days of candles has about one tenth the variance of a close to close estimate from the same 20 days, so the high and low carry most of a short sample information about volatility. The same test shows the limit: when news lands overnight, range only estimators miss it entirely, which is exactly what the Allied price collapse shows on real data.
