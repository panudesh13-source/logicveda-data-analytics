
# # import pandas as pd
# # from pathlib import Path

# # data_folder = Path("data/raw")

# # all_issues = []

# # for file in data_folder.glob("*"):

# #     if file.suffix.lower() == ".csv":
# #         df = pd.read_csv(file)

# #     elif file.suffix.lower() in [".xlsx", ".xls"]:
# #         df = pd.read_excel(file)

# #     else:
# #         continue

# #     print(f"\nChecking file: {file.name}")
# #     print("Total rows:", len(df))

# #     # 1. Check missing values
# #     for column in df.columns:
# #         missing = df[column].isna() | (
# #             df[column].astype(str).str.strip() == ""
# #         )

# #         for index in df[missing].index:
# #             all_issues.append({
# #                 "file": file.name,
# #                 "row": index + 2,
# #                 "column": column,
# #                 "issue": "Missing value"
# #             })

# #     # 2. Check duplicate rows
# #     duplicates = df.duplicated(keep=False)

# #     for index in df[duplicates].index:
# #         all_issues.append({
# #             "file": file.name,
# #             "row": index + 2,
# #             "column": "Entire row",
# #             "issue": "Duplicate row"
# #         })

# #     print("Duplicate rows:", duplicates.sum())

# # # 3. Save validation report
# # report = pd.DataFrame(all_issues)

# # report.to_csv(
# #     "reports/validation_report.csv",
# #     index=False
# # )

# # print("\nValidation completed!")
# # print("Total issues found:", len(report))


# import pandas as pd
# from pathlib import Path

# from schema import purchase_schema
# from duplicate_check import find_duplicates

# # Project folders
# DATA_FOLDER = Path("data/raw")
# REPORT_FOLDER = Path("reports")

# REPORT_FOLDER.mkdir(parents=True, exist_ok=True)

# all_issues = []

# # Read monthly files
# for file in DATA_FOLDER.glob("*"):

#     if file.suffix.lower() == ".csv":
#         df = pd.read_csv(file)

#     elif file.suffix.lower() in [".xlsx", ".xls"]:
#         df = pd.read_excel(file)

#     else:
#         continue

#     print(f"\nChecking: {file.name}")
#     print("Total records:", len(df))

#     # Check missing values
#     for column in df.columns:

#         missing = (
#             df[column].isna()
#             | df[column].astype(str).str.strip().eq("")
#         )

#         for index in df[missing].index:
#             all_issues.append({
#                 "file": file.name,
#                 "row": index + 2,
#                 "column": column,
#                 "issue": "Missing value"
#             })

#     # Check schema validation
#     try:
#         purchase_schema.validate(df, lazy=True)

#         print("Schema validation passed")

#     except Exception as error:

#         print("Schema validation failed")

#         if hasattr(error, "failure_cases"):

#             failures = error.failure_cases

#             for _, failure in failures.iterrows():

#                 all_issues.append({
#                     "file": file.name,
#                     "row": failure.get("index", "Unknown"),
#                     "column": failure.get("column", "Unknown"),
#                     "issue": str(failure.get("failure_case", "Validation failed"))
#                 })

#         else:
#             all_issues.append({
#                 "file": file.name,
#                 "row": "Unknown",
#                 "column": "Multiple",
#                 "issue": str(error)
#             })

#     # Check duplicates
#     duplicate_report = find_duplicates(df)

#     for index in duplicate_report.index:
#         all_issues.append({
#             "file": file.name,
#             "row": index + 2,
#             "column": "Entire row",
#             "issue": "Duplicate record"
#         })

#     print("Duplicate records:", len(duplicate_report))

# # Generate final report
# report = pd.DataFrame(
#     all_issues,
#     columns=["file", "row", "column", "issue"]
# )

# report.to_csv(
#     REPORT_FOLDER / "validation_report.csv",
#     index=False
# )

# print("\nValidation completed!")
# print("Total issues:", len(report))
# print("Report saved in reports/validation_report.csv")


# import pandas as pd
# from pathlib import Path

# from schema import purchase_schema
# from duplicate_check import find_duplicates

# # Project folders
# BASE_DIR = Path(__file__).resolve().parent.parent

# DATA_FOLDER = BASE_DIR / "data" / "raw"
# REPORT_FOLDER = BASE_DIR / "reports"

# REPORT_FOLDER.mkdir(parents=True, exist_ok=True)

# all_issues = []
# all_summaries = []
# all_duplicates = []

# # Read monthly files
# for file in DATA_FOLDER.glob("*"):

#     if file.suffix.lower() == ".csv":
#         df = pd.read_csv(file)

#     elif file.suffix.lower() in [".xlsx", ".xls"]:
#         df = pd.read_excel(file)

#     else:
#         continue

#     print("\n" + "=" * 70)
#     print(f"FILE NAME: {file.name}")
#     print("=" * 70)

#     print("\nMONTHLY DATA TABLE")
#     print(df.head(20).to_string(index=False))

#     print("\nTotal Records:", len(df))

#     # 1. Missing value checks
#     missing_counts = {}

#     for column in df.columns:

#         missing = (
#             df[column].isna()
#             | df[column].astype(str).str.strip().eq("")
#         )

#         missing_counts[column] = int(missing.sum())

#         for index in df[missing].index:

#             all_issues.append({
#                 "file": file.name,
#                 "row": index + 2,
#                 "column": column,
#                 "issue": "Missing value"
#             })

#     # 2. Schema validation
#     schema_failures = pd.DataFrame()

#     try:
#         purchase_schema.validate(df, lazy=True)
#         print("\nSchema validation: PASSED")

#     except Exception as error:

#         print("\nSchema validation: FAILED")

#         if hasattr(error, "failure_cases"):
#             schema_failures = error.failure_cases.copy()

#             for _, failure in schema_failures.iterrows():

#                 column = failure.get("column", "Unknown")
#                 row = failure.get("index", "Unknown")

#                 all_issues.append({
#                     "file": file.name,
#                     "row": row + 2 if isinstance(row, int) else row,
#                     "column": column,
#                     "issue": str(failure.get("failure_case"))
#                 })

#         else:
#             all_issues.append({
#                 "file": file.name,
#                 "row": "Unknown",
#                 "column": "Multiple",
#                 "issue": str(error)
#             })

#     # 3. Column-wise validation summary
#     for column in df.columns:

#         missing_count = missing_counts[column]

#         if not schema_failures.empty:
#             column_failures = schema_failures[
#                 schema_failures["column"] == column
#             ]
#             schema_count = len(column_failures)
#         else:
#             schema_count = 0

#         total_invalid = max(missing_count, schema_count)

#         rule = (
#             str(purchase_schema.columns[column].checks)
#             if column in purchase_schema.columns
#             else "No schema rule defined"
#         )

#         status = "PASS" if total_invalid == 0 else "FAIL"

#         all_summaries.append({
#             "File": file.name,
#             "Column": column,
#             "Validation Rule": rule,
#             "Total Rows": len(df),
#             "Invalid Rows": total_invalid,
#             "Status": status
#         })

#     # 4. Duplicate checks
#     duplicate_report = find_duplicates(df)

#     print("\nDuplicate Records:", len(duplicate_report))

#     for index, row in duplicate_report.iterrows():

#         all_duplicates.append({
#             "File": file.name,
#             "Row": index + 2,
#             "Reason": "Duplicate record",
#             **row.to_dict()
#         })

#         all_issues.append({
#             "file": file.name,
#             "row": index + 2,
#             "column": "Entire row",
#             "issue": "Duplicate record"
#         })


# # 5. Create DataFrames
# summary_df = pd.DataFrame(all_summaries)

# issues_df = pd.DataFrame(
#     all_issues,
#     columns=["file", "row", "column", "issue"]
# )

# duplicates_df = pd.DataFrame(all_duplicates)


# # 6. Display results in tabular format
# print("\n" + "=" * 70)
# print("COLUMN VALIDATION SUMMARY")
# print("=" * 70)

# if not summary_df.empty:
#     print(summary_df.to_string(index=False))
# else:
#     print("No monthly data files found.")

# print("\n" + "=" * 70)
# print("VALIDATION ISSUES")
# print("=" * 70)

# if not issues_df.empty:
#     print(issues_df.to_string(index=False))
# else:
#     print("No validation issues found.")

# print("\n" + "=" * 70)
# print("DUPLICATE RECORDS")
# print("=" * 70)

# if not duplicates_df.empty:
#     print(duplicates_df.to_string(index=False))
# else:
#     print("No duplicate records found.")


# # 7. Save CSV reports
# summary_df.to_csv(
#     REPORT_FOLDER / "validation_summary.csv",
#     index=False
# )

# issues_df.to_csv(
#     REPORT_FOLDER / "validation_report.csv",
#     index=False
# )

# duplicates_df.to_csv(
#     REPORT_FOLDER / "duplicate_rows.csv",
#     index=False
# )


# # 8. Save all reports in one Excel workbook
# with pd.ExcelWriter(
#     REPORT_FOLDER / "HarvestIQ_Validation_Report.xlsx",
#     engine="openpyxl"
# ) as writer:

#     summary_df.to_excel(
#         writer, sheet_name="Validation Summary", index=False
#     )

#     issues_df.to_excel(
#         writer, sheet_name="Validation Issues", index=False
#     )

#     duplicates_df.to_excel(
#         writer, sheet_name="Duplicate Rows", index=False
#     )

# print("\n" + "=" * 70)
# print("VALIDATION PIPELINE COMPLETED!")
# print("=" * 70)

# print("Total columns checked:", len(summary_df))
# print("Total issues:", len(issues_df))
# print("Total duplicate rows:", len(duplicates_df))

# print("\nReports saved in:", REPORT_FOLDER)


import pandas as pd
from pathlib import Path

from schema import purchase_schema
from duplicate_check import find_duplicates

# Project folders
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_FOLDER = BASE_DIR / "data" / "raw"
REPORT_FOLDER = BASE_DIR / "reports"

REPORT_FOLDER.mkdir(parents=True, exist_ok=True)

all_issues = []
all_summaries = []
all_duplicates = []
all_monthly_data = []

# Get all CSV and Excel files
monthly_files = sorted([
    file for file in DATA_FOLDER.iterdir()
    if file.is_file()
    and file.suffix.lower() in [".csv", ".xlsx", ".xls"]
])

if not monthly_files:
    print("No monthly files found in data/raw folder.")
    raise SystemExit

print("\nTotal Monthly Files Found:", len(monthly_files))

# Process every monthly file
for file in monthly_files:

    print("\n" + "=" * 90)
    print("MONTH:", file.stem)
    print("=" * 90)

    # Read monthly data
    if file.suffix.lower() == ".csv":
        df = pd.read_csv(file)
    else:
        df = pd.read_excel(file)

    df["Source_Month"] = file.stem

    all_monthly_data.append(df.copy())

    print("\nMONTHLY DATA TABLE")
    print(df.to_string(index=False))

    print("\nTotal Records:", len(df))

    # 1. Missing value checks
    missing_counts = {}

    for column in df.columns:

        if column == "Source_Month":
            continue

        missing = (
            df[column].isna()
            | df[column].astype(str).str.strip().eq("")
        )

        missing_counts[column] = int(missing.sum())

        for index in df[missing].index:

            all_issues.append({
                "File": file.name,
                "Row": index + 2,
                "Column": column,
                "Reason": "Missing value"
            })

    # 2. Schema validation
    schema_failures = pd.DataFrame()

    # Exclude the added source column from schema
    validation_df = df.drop(columns=["Source_Month"])

    try:
        purchase_schema.validate(validation_df, lazy=True)

        print("\nSchema Validation: PASSED")

    except Exception as error:

        print("\nSchema Validation: FAILED")

        if hasattr(error, "failure_cases"):

            schema_failures = error.failure_cases.copy()

            for _, failure in schema_failures.iterrows():

                column = failure.get("column", "Unknown")
                row = failure.get("index", "Unknown")

                all_issues.append({
                    "File": file.name,
                    "Row": row + 2 if isinstance(row, int) else row,
                    "Column": column,
                    "Reason": str(failure.get("failure_case"))
                })

        else:
            all_issues.append({
                "File": file.name,
                "Row": "Unknown",
                "Column": "Multiple",
                "Reason": str(error)
            })

    # 3. Column-wise validation summary
    for column in validation_df.columns:

        missing_count = missing_counts[column]

        if not schema_failures.empty:
            column_failures = schema_failures[
                schema_failures["column"] == column
            ]
            schema_count = len(column_failures)
        else:
            schema_count = 0

        invalid_count = max(missing_count, schema_count)

        if column in purchase_schema.columns:
            rule = str(purchase_schema.columns[column].checks)
            if rule == "None":
                rule = "Not null"
        else:
            rule = "No schema rule defined"

        status = "PASS" if invalid_count == 0 else "FAIL"

        all_summaries.append({
            "Month": file.stem,
            "Column": column,
            "Validation Rule": rule,
            "Total Rows": len(df),
            "Invalid Rows": invalid_count,
            "Status": status
        })

    # 4. Duplicate checks
    duplicate_report = find_duplicates(validation_df)

    print("Duplicate Records:", len(duplicate_report))

    for index, row in duplicate_report.iterrows():

        all_duplicates.append({
            "Month": file.stem,
            "Row": index + 2,
            "Reason": "Duplicate record",
            **row.to_dict()
        })

# 5. Combine all monthly data
combined_df = pd.concat(
    all_monthly_data,
    ignore_index=True
)

# 6. Create report DataFrames
summary_df = pd.DataFrame(all_summaries)

issues_df = pd.DataFrame(
    all_issues,
    columns=["File", "Row", "Column", "Reason"]
)

duplicates_df = pd.DataFrame(all_duplicates)

# 7. Display all monthly data together
print("\n" + "=" * 90)
print("ALL 12 MONTHS - COMBINED DATA TABLE")
print("=" * 90)

print(combined_df.to_string(index=False))

print("\nTotal Records in All Months:", len(combined_df))

# 8. Monthly record count
monthly_summary = (
    combined_df.groupby("Source_Month")
    .size()
    .reset_index(name="Total Records")
)

print("\nMONTHLY RECORD SUMMARY")
print(monthly_summary.to_string(index=False))

# 9. Validation summary
print("\nCOLUMN VALIDATION SUMMARY")
print(summary_df.to_string(index=False))

# 10. Validation issues
print("\nVALIDATION ISSUES")

if not issues_df.empty:
    print(issues_df.to_string(index=False))
else:
    print("No validation issues found.")

# 11. Duplicate records
print("\nDUPLICATE RECORDS")

if not duplicates_df.empty:
    print(duplicates_df.to_string(index=False))
else:
    print("No duplicate records found.")

# 12. Save CSV reports
combined_df.to_csv(
    REPORT_FOLDER / "all_months_data.csv",
    index=False
)

monthly_summary.to_csv(
    REPORT_FOLDER / "monthly_summary.csv",
    index=False
)

summary_df.to_csv(
    REPORT_FOLDER / "validation_summary.csv",
    index=False
)

issues_df.to_csv(
    REPORT_FOLDER / "validation_report.csv",
    index=False
)

duplicates_df.to_csv(
    REPORT_FOLDER / "duplicate_rows.csv",
    index=False
)

# 13. Save Excel workbook
excel_path = REPORT_FOLDER / "HarvestIQ_Validation_Report.xlsx"

with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:

    combined_df.to_excel(
        writer, sheet_name="All Monthly Data", index=False
    )

    monthly_summary.to_excel(
        writer, sheet_name="Monthly Summary", index=False
    )

    summary_df.to_excel(
        writer, sheet_name="Validation Summary", index=False
    )

    issues_df.to_excel(
        writer, sheet_name="Validation Issues", index=False
    )

    duplicates_df.to_excel(
        writer, sheet_name="Duplicate Rows", index=False
    )

    # Excel formatting
    for worksheet in writer.sheets.values():

        worksheet.freeze_panes = "A2"
        worksheet.auto_filter.ref = worksheet.dimensions

        for cells in worksheet.columns:

            max_length = max(
                len(str(cell.value)) if cell.value is not None else 0
                for cell in cells
            )

            worksheet.column_dimensions[
                cells[0].column_letter
            ].width = min(max_length + 4, 40)

# 14. Final result
print("\n" + "=" * 90)
print("HARVESTIQ VALIDATION PIPELINE COMPLETED")
print("=" * 90)

print("Monthly Files Processed:", len(monthly_files))
print("Total Records:", len(combined_df))
print("Total Columns Validated:", len(summary_df))
print("Total Issues:", len(issues_df))
print("Duplicate Records:", len(duplicates_df))

print("\nExcel Report Saved:", excel_path)
