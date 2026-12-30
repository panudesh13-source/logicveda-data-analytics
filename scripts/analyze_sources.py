
from pathlib import Path
import pandas as pd

# Project folders
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
APMC_DIR = DATA_DIR / "agmarknet"
OUTPUT_DIR = BASE_DIR / "documentation"

OUTPUT_DIR.mkdir(exist_ok=True)

# 1. Read all client CSV files
client_files = sorted(DATA_DIR.glob("SCGP_kapas_*.csv"))

client_summary = []

for file in client_files:
    df = pd.read_csv(file)

    client_summary.append({
        "File Name": file.name,
        "Total Records": len(df),
        "Columns": len(df.columns),
        "Source": "Client"
    })

client_total = sum(item["Total Records"] for item in client_summary)

# 2. Read Agmarknet files
apmc_summary = []

for file in sorted(APMC_DIR.glob("*.csv")):
    df = pd.read_csv(file, header=1)

    df["Date"] = pd.to_datetime(
        df["Date"],
        format="%d-%m-%Y",
        errors="coerce"
    )

    valid_dates = df["Date"].dropna()

    apmc_summary.append({
        "File Name": file.name,
        "Market": df["Market"].iloc[0],
        "Valid Date Records": len(valid_dates),
        "Unique Dates": valid_dates.nunique(),
        "Duplicate Dates": valid_dates.duplicated().sum(),
        "Source": "Agmarknet"
    })

# 3. Save source summary
summary = client_summary + apmc_summary

pd.DataFrame(summary).to_csv(
    OUTPUT_DIR / "source_summary.csv",
    index=False
)

print("Client CSV files:", len(client_files))
print("Total client records:", client_total)
print("Agmarknet files:", len(apmc_summary))
print("Source summary saved successfully!")
