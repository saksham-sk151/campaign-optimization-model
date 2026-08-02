# Search & Display Campaign Optimization — Budget Reallocation Model

A self-directed portfolio project: a simulated-but-benchmark-grounded ad performance dataset, a
fully formula-driven Excel analysis layer, and a budget reallocation model with a real
diminishing-returns assumption and sensitivity range.

**The scenario:** A performance marketing team runs paid Search (Google, Bing, Naver) and Display
(Facebook, Instagram) campaigns and needs to know which ones are actually worth the spend, and
what reallocating budget toward the strongest ones would be worth in dollars — not just "ROAS
looks higher here." This project works through that end to end: (1) simulate six months of
daily, campaign-level cost/click/conversion/revenue data, grounded in real cited 2026 industry
benchmarks rather than invented numbers, since real campaign-level ad performance data is
commercially sensitive and never published; (2) build an Excel workbook where every summary
number is a live `SUMIFS`/`IFERROR` formula against the raw data, not a pasted value; (3) model a
reallocation from the weakest campaigns to the strongest, with an explicit, adjustable
diminishing-returns discount and a sensitivity table instead of a single fragile number.

## Headline findings

- **Three campaigns return less than the account average by a wide margin** — Facebook
  Prospecting (Interest-Based) at 0.83x ROAS and Instagram Feed Prospecting at 0.54x are actually
  losing money on media spend alone; together with Facebook Prospecting (Lookalike, 1.40x), the
  three account for $300,415 (39%) of total spend against $286,706 of revenue.
- **The three strongest campaigns run 3–4x the account's blended ROAS** — Bing Brand Search
  (15.11x), Google Brand Search (10.87x), and Facebook Retargeting for cart abandoners (9.51x),
  against a 3.45x blended average across all 11 campaigns.
- **Reallocating 20% of the weak campaigns' spend to the strong ones — after a conservative 15%
  diminishing-returns discount — projects a $493,198 (+18.4%) net revenue lift on unchanged total
  spend.** A four-scenario sensitivity table (0%–45% discount) brackets this between +11.1% and
  +22.0%, so the recommendation is a range, not a point estimate.
- Total simulated spend: $778,305. Total simulated revenue: $2,683,326.

Full formulas, the sensitivity table, and documented caveats are in the workbook's "Budget
Reallocation Model" sheet.

## Project structure

```
campaign-optimization-project/
├── data/
│   └── campaign_performance_simulated.csv   # 1,991 rows: 11 campaigns × 181 days, Feb–Jul 2026
├── scripts/
│   ├── generate_campaign_data.py            # generates the CSV above (fixed seed = reproducible)
│   └── build_workbook.py                    # generates the .xlsx from the CSV, formulas only
├── outputs/
│   └── Campaign_Optimization_Model.xlsx     # the workbook: Raw Data, Campaign Summary,
│                                             # Channel-Platform-BidStrategy, Monthly Trend,
│                                             # Budget Reallocation Model, Dashboard
├── SIMULATION_METHODOLOGY.md                # what's simulated vs. real, and why, with sources
└── README.md                                # this file
```

## How to run it

1. **Install dependencies:**
   ```bash
   pip install pandas numpy openpyxl python-docx
   ```
2. **Reproduce the dataset** (optional — `data/campaign_performance_simulated.csv` is already
   included; the seed is fixed so re-running this produces a byte-identical file):
   ```bash
   python3 scripts/generate_campaign_data.py
   ```
3. **Rebuild the workbook:**
   ```bash
   python3 scripts/build_workbook.py
   ```
   This reads the CSV and writes every sheet in `outputs/Campaign_Optimization_Model.xlsx` from
   scratch, including all formulas and the three native charts. Open the result in Excel (or
   LibreOffice) and it recalculates automatically — no separate step needed.

## What's in the workbook

| Sheet | What it does |
|---|---|
| Read Me | Sheet guide, color legend, a pointer to build a PivotTable/PivotChart yourself off Raw Data as practice |
| Raw Data | 1,991 rows as a native Excel Table ("RawData"), ready to drop into a PivotTable |
| Campaign Summary | Every campaign's totals and rates (CTR, CPC, CVR, CPA, ROAS), ranked by ROAS — entirely `SUMIFS`/`IFERROR` formulas |
| Channel-Platform-BidStrategy | The same metrics cut by channel, platform, and bid strategy |
| Monthly Trend | Cost, revenue, and ROAS by month, split Search vs. Display, using `DATE()`-based date-range formulas |
| Budget Reallocation Model | The optimization: two blue input cells, a per-campaign reallocation table, a 4-scenario sensitivity cross-check, and documented caveats |
| Dashboard | Four live KPI cards and three native charts (ROAS by campaign, monthly cost vs. revenue, cost/revenue by bid strategy) |

## Notes on the data

The campaign-level data is **simulated, not real** — see `SIMULATION_METHODOLOGY.md` for exactly
why (no public dataset contains real campaign-level cost/revenue data — it's commercially
sensitive and platforms don't release it) and how each parameter was chosen. Every CTR, CPC, and
conversion-rate range used to generate the data is a real, cited 2026 Google Ads / Meta industry
benchmark; only the specific advertiser, its 11 campaigns, and the day-to-day figures are
simulated. The mechanics of the reallocation model — the formulas, the ranking logic, the
sensitivity approach — would apply unchanged to real data; the specific dollar figures would not.

## Process, not just output

Every file in `outputs/` is generated by a script in `scripts/`, not created or edited by hand —
`build_workbook.py` writes formulas (`SUMIFS`, `IFERROR`, `RANK`, nested `IF`), never a
Python-computed result pasted in as a static value, so the workbook actually recalculates if the
underlying data changes. The workbook was verified with a headless-LibreOffice recalculation pass
after every sheet was added (zero formula errors across 397 formulas), and cross-checked against
the pandas-computed totals from the source data at each step — not just trusted because the
recalc came back clean.
