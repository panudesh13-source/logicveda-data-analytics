
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_FILE = BASE_DIR / "reports" / "all_months_data.csv"

OUTPUT_FILE = (
    BASE_DIR / "reports" / "monthly_business_analysis.csv"
)

df = pd.read_csv(DATA_FILE)

# Convert date
df["TXN_DATE"] = pd.to_datetime(
    df["TXN_DATE"],
    errors="coerce",
    format="mixed",
    dayfirst=True
)

# Create month column
df["Month"] = df["TXN_DATE"].dt.to_period("M").astype(str)

# Monthly business summary
monthly = df.groupby("Month").agg(
    Total_Transactions=("TXN_NO", "count"),
    Total_Quantity=("QTY", "sum"),
    Average_Rate=("RATE", "mean"),
    Total_Amount=("AMOUNT", "sum")
).reset_index()

monthly["Average_Rate"] = monthly["Average_Rate"].round(2)

monthly.to_csv(OUTPUT_FILE, index=False)

print("\nMONTHLY BUSINESS ANALYSIS")
print(monthly.to_string(index=False))

print("\nReport saved:", OUTPUT_FILE)
