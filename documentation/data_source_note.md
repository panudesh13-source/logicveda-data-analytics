
# HarvestIQ - Data Source Documentation

## 1. Project Overview

Project: HarvestIQ Phase 1 - Data Foundation and Market Analytics

Client: Saurashtra Cotton Ginning and Pressing Pvt. Ltd.

Reporting Period: 1 December 2025 to 30 November 2026

## 2. Client Purchase Data

Source: Client-provided CSV files

Number of Files: 12

Total Records: 4,235

Files cover December 2025 to November 2026.

The monthly file details are recorded in source_summary.csv.

## 3. Agmarknet Data

Source: Agmarknet

Markets:
- Gondal APMC
- Rajkot APMC

Commodity: Cotton

Price Unit: Rs./Quintal

Arrival Unit: Metric Tonnes

Valid dated records:
- Gondal APMC: 157
- Rajkot APMC: 285

## 4. Data Quality Notes

- Two non-date/footer rows were excluded from each Agmarknet file.
- No duplicate valid dates were found in either APMC file.
- Dates not listed in the downloaded report must be verified against market holidays and data availability.
- Client purchase data contains personal information. Raw files must not be shared in a public repository.

## 5. Download Information

Client Data: Client-provided files.

Agmarknet Download Date: [Enter actual download date]

## 6. Supporting Files

- source_summary.csv
- analyze_sources.py
