
# import pandas as pd
# from pathlib import Path

# # Project folder
# BASE_DIR = Path(__file__).resolve().parent.parent

# # Existing combined dataset
# DATA_FILE = BASE_DIR / "reports" / "all_months_data.csv"

# print("\n========== HARVESTIQ DATA INSPECTION ==========\n")

# # Check file
# if not DATA_FILE.exists():
#     print("ERROR: all_months_data.csv not found!")
#     raise SystemExit

# # Load dataset
# df = pd.read_csv(DATA_FILE)

# # 1. Dataset information
# print("1. DATASET OVERVIEW")
# print("Total Rows:", len(df))
# print("Total Columns:", len(df.columns))
# print("Column Names:", df.columns.tolist())

# # 2. Data types
# print("\n2. DATA TYPES")
# print(df.dtypes)

# # 3. Missing values
# print("\n3. MISSING VALUES")
# print(df.isnull().sum())

# # 4. Duplicate records
# print("\n4. DUPLICATE RECORDS")
# print("Total Duplicates:", df.duplicated().sum())

# # 5. Numerical analysis
# print("\n5. NUMERICAL SUMMARY")
# print(df.describe().to_string())

# # # 6. Date analysis
# # print("\n6. DATE ANALYSIS")

# # if "Purchase_Date" in df.columns:
# #     dates = pd.to_datetime(
# #         df["Purchase_Date"], errors="coerce"
# #     )

# #     print("Valid Dates:", dates.notna().sum())
# #     print("Invalid Dates:", dates.isna().sum())

# #     if dates.notna().any():
# #         print("Start Date:", dates.min())
# #         print("End Date:", dates.max())
# # else:
# #     print("Purchase_Date column not found.")


# # 6. Date Analysis
# print("\n6. DATE ANALYSIS")

# if "TXN_DATE" in df.columns:
#     dates = pd.to_datetime(
#         df["TXN_DATE"], errors="coerce"
#     )

#     print("Valid Dates:", dates.notna().sum())
#     print("Invalid Dates:", dates.isna().sum())

#     if dates.notna().any():
#         print("Start Date:", dates.min())
#         print("End Date:", dates.max())

#         print("\nMonthly Transaction Count:")

#         monthly = dates.dropna().dt.to_period("M").value_counts()
#         print(monthly.sort_index())


# # # 7. Grade analysis
# # print("\n7. GRADE ANALYSIS")

# # if "Grade" in df.columns:
# #     print(df["Grade"].value_counts(dropna=False))
# # else:
# #     print("Grade column not found.")


# # 7. Grade Analysis
# print("\n7. GRADE ANALYSIS")

# if "GRADE" in df.columns:
#     print(df["GRADE"].value_counts(dropna=False))
# else:
#     print("GRADE column not found.")


# # 8. Market data files
# print("\n8. MARKET DATA FILES")

# MARKET_DIR = BASE_DIR / "market_data"

# if MARKET_DIR.exists():
#     files = list(MARKET_DIR.rglob("*.csv"))

#     for file in files:
#         print(file.relative_to(BASE_DIR))

#     if not files:
#         print("No CSV files found in market_data.")
# else:
#     print("market_data folder not found.")

# print("\n========== INSPECTION COMPLETED ==========")



import pandas as pd
from pathlib import Path

# Project folder
BASE_DIR = Path(__file__).resolve().parent.parent

# Existing combined dataset
DATA_FILE = BASE_DIR / "reports" / "all_months_data.csv"

print("\n========== HARVESTIQ DATA INSPECTION ==========\n")

# Check file
if not DATA_FILE.exists():
    print("ERROR: all_months_data.csv not found!")
    raise SystemExit

# Load dataset
df = pd.read_csv(DATA_FILE)

# 1. Dataset information
print("1. DATASET OVERVIEW")
print("Total Rows:", len(df))
print("Total Columns:", len(df.columns))
print("Column Names:", df.columns.tolist())

# 2. Data types
print("\n2. DATA TYPES")
print(df.dtypes)

# 3. Missing values
print("\n3. MISSING VALUES")
print(df.isnull().sum())

# 4. Duplicate records
print("\n4. DUPLICATE RECORDS")
print("Total Duplicates:", df.duplicated().sum())

# 5. Numerical analysis
print("\n5. NUMERICAL SUMMARY")
print(df.describe().to_string())

# 6. Date Analysis
print("\n6. DATE ANALYSIS")

if "TXN_DATE" in df.columns:

    dates = pd.to_datetime(
        df["TXN_DATE"],
        errors="coerce",
        format="mixed",
        dayfirst=True
    )

    print("Valid Dates:", dates.notna().sum())
    print("Invalid Dates:", dates.isna().sum())

    if dates.notna().any():

        print("Start Date:", dates.min())
        print("End Date:", dates.max())

        print("\nMonthly Transaction Count:")

        monthly = (
            dates.dropna()
            .dt.to_period("M")
            .value_counts()
            .sort_index()
        )

        print(monthly)

else:
    print("TXN_DATE column not found.")

# 7. Grade Analysis
print("\n7. GRADE ANALYSIS")

if "GRADE" in df.columns:

    grade_summary = df["GRADE"].value_counts(
        dropna=False
    )

    print(grade_summary)

else:
    print("GRADE column not found.")

# 8. Market Data Files
print("\n8. MARKET DATA FILES")

MARKET_DIR = BASE_DIR / "market_data"

if MARKET_DIR.exists():

    files = list(MARKET_DIR.rglob("*.csv"))

    for file in files:
        print(file.relative_to(BASE_DIR))

    if not files:
        print("No CSV files found in market_data.")

else:
    print("market_data folder not found.")

print("\n========== INSPECTION COMPLETED ==========")
