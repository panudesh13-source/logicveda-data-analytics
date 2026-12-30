# Proposed Design Document: HarvestIQ Phase 1, Saurashtra Kapas Data Analytics

Client: Saurashtra Cotton Ginning and Pressing Pvt. Ltd. (Gondal, Rajkot)
Client contact: Hetal Patel, Finance Head
Release target: Phase 1 (v1.0.0)
Status: Revision 4 – January Release morning sheet approved by client
Date sent to client: 18/12/2026
Prepared by: Iddrisu Sualihu
Revision 3 approval: First slice only (SCGP_kapas_2025_12.csv), received 18/12/2026 from Hetal Patel.
Revision 4 approval: January morning sheet terms approved by Hetal Patel on 30/12/2026.
Approval scope: Daily morning sheet included in January release under the approved terms. Loading and Rajkot rate integration can start before the January release date.
Still open: Broker identification rule; MARKET = "Gondal" treated as Gondal yard; moisture adjustment calculation per point, if not separately confirmed.

---

## Purpose and scope

This document describes the Phase 1 (v1.0.0) data pipeline and market analytics for Saurashtra Cotton Ginning and Pressing Pvt. Ltd.

The pipeline loads the 12 monthly purchase files (SCGP_kapas_purchases_Dec25_Nov26.zip), checks every row, and compares each purchase with the same-day, same-grade APMC price for its market. All prices are put on a 12 per cent moisture basis before the comparison.

- Gondal yard purchases are compared with Gondal APMC.
- Gate purchases (MARKET = "Factory gate") are compared with Rajkot APMC.

The client's questions are: does the factory pay above the Rajkot market to keep farmers, and what does it cost?

Forecasting is outside the scope of Phase 1 and is planned for Release 2.0.

## First slice and approval

The first slice is SCGP_kapas_2025_12.csv (December 2025, 563 rows, 18 columns). It is the only file processed so far.

SCGP_kapas_2026_01.csv was opened by mistake during schema inspection. It has not been processed, and none of its rows appear in any table or count in this document.

No build work beyond the first slice starts until the client approves this design in writing. A verbal OK does not count. An email reply or written OK is required, and the approval date is recorded in this document and on the platform.

## Source files

- 12 monthly purchase CSVs from SCGP_kapas_purchases_Dec25_Nov26.zip. Same format as SCGP_kapas_2025_12.csv, with 18 columns: TXN_NO, TXN_DATE, TYPE, PARTY_CODE, PARTY_NAME, MOBILE, VILLAGE, VARIETY, GRADE, QTY, UNIT, RATE, AMOUNT, MARKET, PAY_DATE, REMARKS, MOISTURE, DEDUCTION_KG.
- Client Business Requirements Document (SaurashtraGinBRDv1.0.pdf) and report templates (SaurashtraGin_report_formats.pdf).
- Public daily Gondal APMC and Rajkot APMC prices and arrivals, from Agmarknet and data.gov.in (see Public market data).

## Data flow

Input: the source files listed above.

Cleaning steps, in order:

1. Read every column as text. PARTY_NAME and MOBILE are dropped when the clean working data is built, so they never enter analytic tables, logs or outputs.
2. Standardise dates to ISO YYYY-MM-DD. Mixed formats in the file include 20-Dec-25, 2025-12-23, 5-Dec-25, 30-12-2025 and 26/12/25. Dates are read day-first (DD/MM/YY), which the file supports (for example 30-12-2025 and 06/01/26).
3. Standardise units to Man: Kg ÷ 20 = Man; Qtl × 5 = Man; Man as recorded.
4. Set the rate basis per row using the amount check in Checks. The UNIT column does not reliably show the rate basis, so the basis is decided from AMOUNT.
5. Keep PARTY_CODE as the farmer identifier.
6. Moisture: "High" is kept as a text value and flagged. It is treated as 12 per cent, as the client instructed, so no number is guessed. A number or a number with % becomes a numeric percentage. Blank moisture is quarantined.
7. Deductions: a plain number is kg. A value with a percent sign (for example "1%") is 1 per cent of the transaction weight, converted to kg. Blank deduction is quarantined.
8. Route each row to exactly one bucket: clean, quarantined, or excluded (sales).
9. Benchmark routing:
   - MARKET = "Gondal yard" → matched to the same-day, same-grade Gondal APMC price.
   - MARKET = "Factory gate" → matched to the same-day, same-grade Rajkot APMC price.
   - MARKET = "Gondal" (without "yard") → treated as Gondal yard. This is an assumption awaiting client confirmation.
   - Blank MARKET → quarantined (see Row accounting).

Output: Parquet files, queried with DuckDB. Raw and quarantined records are kept separate from the clean dimension and fact tables. Weekly and monthly summary tables feed the Streamlit dashboard, the findings report (up to six pages), the populated report templates, and the data quality note.

## Tables and how they are built

Build order: raw load, then validate, then quarantine or clean, then fact table, then weekly summary.

**Step 1: Raw and quarantine layer (stored locally, outside Git)**

- Raw_kapas_purchases: every source row, unchanged, with source file name and load timestamp. This copy contains PARTY_NAME and MOBILE, so it stays on the local machine only. It is never committed to Git or shared.
- Raw_APMC_prices: daily Gondal APMC and Rajkot APMC prices and arrivals, unchanged, with source metadata and a missing-day audit log.
- Quarantined_records: every rejected row, with its source line number, TXN_NO, one reason code, and the row counts for its file. It holds no names or mobile numbers.

**Step 2: Clean warehouse layer (DuckDB over Parquet, built with documented SQL)**

- dim_calendar: date, day, week, month, season.
- dim_variety_grade: standard variety and grade lookup, using the proposed mappings in the Decision log until the client confirms them.
- dim_farmer: PARTY_CODE and VILLAGE only. PARTY_NAME and MOBILE are excluded.
- dim_APMC_calendar_audit: trading days, missing Gondal and Rajkot dates, and fetch timestamps.
- fact_kapas_purchases: one row per clean purchase. Columns: TXN_NO, TXN_DATE, PAY_DATE, payment delay in days, VARIETY, GRADE, MARKET, benchmark market, MOISTURE, High flag, weight in Man, deduction kg, net weight in Man, 12%-adjusted weight, rate per Man, AMOUNT, broker flag, broker commission (separate, for broker rows only), APMC benchmark rate per Man, and spread.
- agg_weekly_price_comparison: weekly roll-up of factory purchase prices against Gondal APMC and Rajkot APMC, with the total rupee variance.

Every table is built with SQL saved in the repository, so each table can be rebuilt from the raw layer.

## Row accounting

Every row in every file must be accounted for. For each file:

Input rows = Clean rows + Quarantined rows + Excluded (sales) rows

Each row is counted in exactly one column. The check must pass before a file is marked done. If it fails, the build stops.

Rule order: each quarantined row gets only its first failing reason, checked in this order:

1. DUPLICATE_TXN_NO
2. UNKNOWN_TYPE
3. MISSING_PARTY_CODE
4. MISSING_MARKET
5. INVALID_DATE (TXN_DATE or PAY_DATE)
6. MISSING_PAY_DATE
7. PAY_BEFORE_TXN
8. UNKNOWN_UNIT
9. MISSING_QTY_UNIT_RATE
10. NON_NUMERIC_OR_NEGATIVE
11. MISSING_MOISTURE
12. MISSING_DEDUCTION
13. AMOUNT_MISMATCH

Excluded (sales) rows are checked for TYPE only. They are counted under Excluded and are not quarantined.

**Results per file**

| File | Input | Clean | Quarantined | Excluded (sales) | Check |
|---|---|---|---|---|---|
| SCGP_kapas_2025_12.csv | 563 | 205 | 305 | 53 | PASS (205 + 305 + 53 = 563) |
| SCGP_kapas_2026_01.csv | not processed (opened by mistake) | | | | |
| SCGP_kapas_2026_02.csv to 2026_11.csv | not yet processed | | | | |

**Reconciliation for SCGP_kapas_2025_12.csv**

| Step | Rows | Calculation |
|---|---|---|
| Input rows in file | 563 | |
| Excluded (sales: Lint Sale, Seed Sale, Sale) | 53 | |
| Purchase rows checked against the rules | 510 | 563 − 53 |
| Clean | 205 | |
| Quarantined | 305 | 510 − 205 |

**Quarantined rows by reason for SCGP_kapas_2025_12.csv**

Each quarantined row is counted once, under the first rule it fails.

| # | Reason code | Rows | Basis |
|---|---|---|---|
| 1 | DUPLICATE_TXN_NO | 5 | Duplicate check |
| 2 | UNKNOWN_TYPE | 0 | Type check |
| 3 | MISSING_PARTY_CODE | 22 | Our proposal; awaiting client decision |
| 4 | MISSING_MARKET | 156 | Our proposal; awaiting client decision |
| 5 | INVALID_DATE | 0 | Date check |
| 6 | MISSING_PAY_DATE | 29 | Our proposal; awaiting client decision |
| 7 | PAY_BEFORE_TXN | 4 | Date check |
| 8 | UNKNOWN_UNIT | 0 | Unit check |
| 9 | MISSING_QTY_UNIT_RATE | 0 | Blank check |
| 10 | NON_NUMERIC_OR_NEGATIVE | 0 | Number check |
| 11 | MISSING_MOISTURE | 40 | Client answer (set aside); assumption to confirm |
| 12 | MISSING_DEDUCTION | 46 | Client answer (set aside); assumption to confirm |
| 13 | AMOUNT_MISMATCH | 3 | Rate basis and amount check |
| | Total quarantined | 305 | 5 + 22 + 156 + 29 + 4 + 40 + 46 + 3 = 305 |

Reasons with 0 rows are listed so that every code the pipeline can produce appears in the table.

**Full list of reason codes the pipeline can produce**

- DUPLICATE_TXN_NO: TXN_NO already seen earlier in the same file. The first occurrence is kept.
- UNKNOWN_TYPE: TYPE is not a purchase type (Kapas Kharidi, Purchase, PUR) or a sales type (Lint Sale, Seed Sale, Sale).
- MISSING_PARTY_CODE: PARTY_CODE is blank.
- MISSING_MARKET: MARKET is blank.
- INVALID_DATE: TXN_DATE or PAY_DATE cannot be read as a date.
- MISSING_PAY_DATE: PAY_DATE is blank.
- PAY_BEFORE_TXN: PAY_DATE is earlier than TXN_DATE.
- UNKNOWN_UNIT: UNIT is not Kg, Man or Qtl.
- MISSING_QTY_UNIT_RATE: QTY, UNIT or RATE is blank.
- NON_NUMERIC_OR_NEGATIVE: QTY, RATE, AMOUNT, moisture or deduction is not a valid non-negative number.
- MISSING_MOISTURE: MOISTURE is blank.
- MISSING_DEDUCTION: DEDUCTION_KG is blank.
- AMOUNT_MISMATCH: AMOUNT matches neither rate basis within 1%.

Excluded (not quarantined): rows whose TYPE is Lint Sale, Seed Sale or Sale. They are counted, kept in the raw layer, and not analysed.

Flagged rows: 29 clean rows have MOISTURE "High" and carry the High flag. They stay in the clean table, treated as 12 per cent.

**Rate basis of the 208 rows that reached the amount check (205 clean, 3 mismatched)**

- 144 match the per-Man basis.
- 61 match the per-Qtl basis, so their RATE is divided by 5 to get a per-Man rate.
- 3 match neither basis and are quarantined as AMOUNT_MISMATCH.

## Measures

Each measure is defined once in the metrics layer and reused by SQL queries, reports and the dashboard.

**Weight and deduction**

- Weight in Man: Kg ÷ 20; Qtl × 5; Man as recorded.
- Deduction in kg: if DEDUCTION_KG is a number, it is kg. If it is "x%", deduction kg = weight in kg × x ÷ 100 (the client's instruction: 1% means 1 per cent of weight).
- Net weight (Man): weight in Man − (deduction kg ÷ 20).

**Moisture (12 per cent basis)**

Every row is put on the 12 per cent basis before the comparison, including rows below 12 per cent. The client set the 12 per cent basis. The reduction rate is our proposal and awaits client confirmation.

- Moisture difference (points) = moisture − 12. "High" counts as 12, so its difference is 0.
- Moisture adjustment % = 1 per cent of weight for each full point of difference. It is positive above 12 and negative below 12.
- 12%-adjusted weight (Man) = net weight (Man) × (1 − moisture adjustment % ÷ 100).

Worked examples (both use a net weight of 100 Man and a purchase amount of Rs 120,000, which is Rs 1,200 per Man):

| Moisture | Difference from 12 | Adjustment | 12%-adjusted weight | Effective price per Man (12% basis) |
|---|---|---|---|---|
| 14 per cent | +2 points | +2% (weight reduced) | 100 × (1 − 0.02) = 98 Man | 120,000 ÷ 98 = Rs 1,224.49 |
| 10 per cent | −2 points | −2% (weight increased) | 100 × (1 + 0.02) = 102 Man | 120,000 ÷ 102 = Rs 1,176.47 |

At 14 per cent, the 100 Man contains water, so on the 12 per cent basis it is only 98 Man. At 10 per cent, the cotton is drier, so on the 12 per cent basis it is 102 Man. Every row is put on the same basis, so prices can be compared.

A "High" row is treated as 12 per cent. Its adjustment is 0%, and the High flag is kept.

**Price**

- Rate per Man: if AMOUNT matches the per-Man basis, RATE is used as is. If it matches the per-Qtl basis, RATE ÷ 5.
- Effective price per Man (12% basis): AMOUNT ÷ 12%-adjusted weight (Man). AMOUNT is the price paid. No commission is deducted from it.
- Same-day APMC rate per Man: the same-day, same-grade APMC price for the matched market, converted to per Man.
- Market spread per Man: effective price per Man − same-day APMC rate per Man. Positive means the factory paid above market.
- Total cost impact (Rs): market spread per Man × 12%-adjusted weight (Man). Positive means extra cost over market.
- Weekly variance (Rs): sum of total cost impact by week, for each APMC benchmark.

**Broker commission**

- Broker commission (Rs): 1 per cent of AMOUNT, for rows identified as broker purchases only. It is charged on top of the purchase price and is shown as a separate cost. It is not part of the per-Man rate or the effective price.
- Broker purchases are compared with the APMC benchmark on the same basis as direct purchases.
- Open item: the source files have no broker column. How broker purchases are identified is awaiting the client's decision. Until then, the broker flag is empty and no broker commission is calculated.

**Payment**

- Payment delay (days): PAY_DATE − TXN_DATE, in calendar days.

**Client BRD measures** (rejections, holding stock, storage return, net realisation, margins): not yet defined. They are built only after the BRD PDF is read and each definition is agreed with the client. No formula is set for them until then.

## Public market data

- Sources: Agmarknet and data.gov.in.
- Markets: Gondal APMC and Rajkot APMC, daily prices and arrivals, for the same 12-month period as the purchase files (December 2025 to November 2026).
- Commodity name: taken exactly as it appears in the source portal and recorded in the decision log.
- Unit: APMC prices are normally quoted per quintal. They are converted to per Man (1 Qtl = 5 Man), and the conversion is logged.
- Logging: for each fetch, record the source dataset name, the fetch date and time, and every trading day a market has no data.
- No manual edits are made to any source data.
- Storage: Raw_APMC_prices holds the unchanged data. dim_APMC_calendar_audit is built from it.
- Missing days are recorded and not filled. Purchase rows that fall on a missing day are reported in the data quality note.
- Data is fetched only after the design is approved.

## Checks

**Schema checks (pandera), run at each pipeline step**

- Correct data types.
- Required and non-null fields.
- Valid date range.
- QTY, RATE and AMOUNT are non-negative numbers.
- Moisture is a number, "High", or a number with %.
- Deduction is a number or a number with %.

**Duplicate check:** a repeated TXN_NO within a file is quarantined. The first occurrence is kept.

**Unit check:** UNIT must be Kg, Man or Qtl. Any other value is quarantined as UNKNOWN_UNIT.

**Rate basis and amount check:** AMOUNT must equal QTY × RATE on one of two bases, within 1% of AMOUNT:

- per Man: Man × RATE
- per Qtl: (Man ÷ 5) × RATE

A row that matches neither basis is quarantined as AMOUNT_MISMATCH. The basis found for each row is counted and logged.

**Date checks:** TXN_DATE and PAY_DATE must be valid dates. PAY_DATE must not be earlier than TXN_DATE.

**Blank checks:** blank PARTY_CODE, MARKET, PAY_DATE, MOISTURE or DEDUCTION_KG is quarantined with its reason code.

**Reconciliation:** the row accounting runs for every file. The build stops if it fails.

**Market data check:** every missing APMC trading day is recorded, not filled.

**Privacy check:** before every commit, scan the code, logs, outputs and repository for PARTY_NAME, MOBILE and any other personal data. The build stops if any is found.

**Evidence file:** quarantine_SCGP_kapas_2025_12.csv contains only TXN_NO, source line number and reason. It has no names or mobile numbers.

## First-slice results (SCGP_kapas_2025_12.csv)

Result: input 563 = clean 205 + quarantined 305 + excluded 53. Check: PASS.

Data observations from the file:

- Duplicate TXN_NO: 5 rows (for example SC10059, SC10250, SC10253, SC10263, SC10489). Each pair has the same data.
- AMOUNT too large by 10 times: SC10189 (200 Man at 1,383.46 should be 276,692; the file shows 2,766,920) and SC10348 (250 Man at 1,465.28 should be 366,320; the file shows 3,663,200).
- Two rate bases in one file: UNIT does not show which basis a row uses, so the basis is set per row from AMOUNT.
- Blank fields: MARKET (156 rows), PAY_DATE (29 rows), PARTY_CODE (22 rows), MOISTURE (40 rows), DEDUCTION_KG (46 rows).
- MARKET contains "Gondal yard", "Gondal" and "Factory gate". Routing rules are in Data flow, step 9.
- Sales rows: 53 (Lint Sale, Seed Sale, Sale) are excluded and counted.
- 29 clean rows have MOISTURE "High" and are flagged.

## Decision log

## Confirmed by client (Hetal Patel's written answers)

1. Benchmark routing: Gondal yard purchases use Gondal APMC. Gate purchases use Rajkot APMC.
2. Broker purchases are compared the same way as direct purchases. The 1% broker commission is charged on top of the price and is not part of it.
3. MOISTURE "High" is flagged and treated as 12 per cent. No value is guessed.
4. DEDUCTION "1%" = 1% of weight.
5. Unclear rate or unit: set aside with a reason (quarantined).
6. Standard moisture basis is 12 per cent.

## Not decided by client (our assumption, awaiting the client's confirmation or rejection)

- **Moisture reduction rate (awaiting confirmation):** every row is put on the 12 per cent basis, including rows below 12 per cent. The adjustment is 1 per cent of weight for each full point above or below 12. The client set the 12 per cent basis but did not state the rate. Worked examples are in the design document (Measures).
- **MARKET "Gondal" without "yard" (awaiting confirmation):** treated as Gondal yard. Logged as an assumption.
- Missing moisture or deduction: set aside with a reason (quarantined).
- Grade mapping:
  - Fine, A and Saaf go to Fine.
  - Medium, B, Good and Avg go to Medium.
  - Kala, C, Low and Stained go to Kala.
- Kapas Kharidi and Purchase are purchases. Sales are excluded. Type PUR is also treated as a purchase.
- Payment delay is in calendar days.
- Report templates are populated from project data.

## Our own proposals (not yet raised with the client)

- Blank PARTY_CODE, MARKET or PAY_DATE: quarantined with its reason code.
- Unit conversion: Qtl = 5 Man; Kg ÷ 20 = Man.
- Rate basis: set per row by the amount check (1% tolerance).
- Dates: read day-first (DD/MM/YY).
- REMARKS "trash" means cotton trash (foreign matter), not a test row. No row is removed for it.
- Quarantine rule order: as listed in Row accounting of the design document.
- Variety mapping:
  - Shankar, Shankar 6 and S-6 as one variety.
  - Bt Cotton, BT, BG-II and Bollgard as one group.
  - Hybrid kept separate.

## Open items (awaiting the client's decision)

- **Broker identification (awaiting client decision):** the source files have no broker column. The client must state the rule (for example a TYPE value, a list of party codes, or a column in another file). Until then, no broker commission is calculated. The 1% commission rule itself is confirmed.
- **BRD measures:** definitions come from SaurashtraGinBRDv1.0.pdf and must be agreed with the client.
- **Approval record:** the client approved Revision 3 for the first slice only on 18/12/2026. Build past the first slice requires separate written approval.
- **Moisture reduction rate (awaiting client confirmation, separate step):** 1 per cent of weight per full point above or below 12. Approved as a proposal only.
## Project risks and mitigations

1. **Client approval delay.** Weeks 2 to 4 wait for written approval. Mitigation: send the revised design by 17 December, follow up after a few days, and build nothing beyond the first slice before approval.
2. **Benchmark coverage.** In December, 156 of 563 rows (28%) have a blank MARKET and cannot be matched to an APMC market. Mitigation: report the count in each file's row accounting and in the data quality note, and ask the client to confirm the rule.
3. **Wrong unit, rate basis or moisture adjustment.** A mistake would misstate every price and spread. Mitigation: set the basis per row from AMOUNT, put every row on the 12 per cent basis, log the counts, and quarantine rows that match neither rate basis.
4. **Reduced coverage from missing values.** 40 rows lack MOISTURE and 46 lack DEDUCTION_KG. Mitigation: show these counts in each file's row accounting so the effect on results is visible.
5. **APMC data gaps and grade matching.** Missing market days weaken the same-day benchmark, and the grade mapping is not yet confirmed. Mitigation: log every missing day without filling it, and confirm the grade mapping before benchmarks are built.
6. **Broker commission cannot be calculated yet.** The source has no broker column. Mitigation: obtain the identification rule from the client before the measure is built.
7. **Personal data.** PARTY_NAME and MOBILE are in the raw file. Mitigation: the raw copy stays local, both fields are dropped when clean data is built, and the privacy check runs before every commit.
8. **BRD measures not defined.** Mitigation: build them only after the BRD PDF is read and the definitions are agreed.
9. **Source data errors** (for example AMOUNT values 10 times too large). Mitigation: the AMOUNT check quarantines these rows with a reason code, and the counts are reported to the client.

## Next steps

1. First slice (SCGP_kapas_2025_12.csv): approved in writing on 18/12/2026. Its row accounting stands at 563 = 205 + 305 + 53.
2. No build work beyond the first slice until the client approves that step in writing.
3. The client confirms the moisture reduction rate (1 per cent per point) separately. Until then, any adjusted figures are marked provisional.
4. Open decisions (broker identification, MARKET = "Gondal") stay open until the client decides.
5. After the next approval, the row-accounting script runs on each remaining month, and each result is added to the row accounting table.
6. Market data is fetched only after written approval, and each fetch is logged as described under Public market data.
7. The approval date is recorded in this document and on the platform.

---

## Revision 4 – January Release: Daily Morning Sheet

**Client approval:** Approved by Hetal Patel on 30/12/2026.

### Approved Requirements

1. Moisture basis: 12 per cent.
2. Rows with MOISTURE recorded as "High" must be flagged.
3. A 1% deduction means 1 per cent of transaction weight.
4. The daily morning sheet must be sent by 9 AM.
5. If the Rajkot APMC rate is unavailable at 9 AM, send the sheet on time and mark the comparison as "Pending - Rate Not Available".
6. Old or estimated Rajkot rates must not be used.
7. Update the comparison when the verified rate becomes available.

### Estimated Effort

- Daily purchase data loading and validation: 2 working days.
- Rajkot APMC rate integration: 2 working days.
- Moisture adjustment and price calculation: 1 working day.
- Morning sheet generation and delivery setup: 1 working day.

**Total: 6 working days.**

Loading and rate integration can start before the January release date.

### Scope Change

Lower-priority dashboard work is deferred to prioritise the daily morning sheet.
