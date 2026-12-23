
# import pandas as pd


# def find_duplicates(df):

#     # Find all duplicate rows
#     duplicates = df[
#         df.duplicated(keep=False)
#     ]

#     return duplicates


# def check_duplicate_summary(df):

#     duplicate_count = df.duplicated().sum()

#     total_records = len(df)

#     unique_records = total_records - duplicate_count

#     print("Total records:", total_records)
#     print("Unique records:", unique_records)
#     print("Duplicate records:", duplicate_count)

#     return duplicate_count



import pandas as pd


def find_duplicates(df):

    duplicates = df[
        df.duplicated(keep=False)
    ].copy()

    return duplicates


def check_duplicate_summary(df):

    duplicate_count = int(df.duplicated().sum())

    total_records = len(df)

    unique_records = total_records - duplicate_count

    summary = pd.DataFrame({
        "Category": [
            "Total Records",
            "Unique Records",
            "Duplicate Records"
        ],
        "Count": [
            total_records,
            unique_records,
            duplicate_count
        ]
    })

    print(summary.to_string(index=False))

    return duplicate_count
