
import pandera.pandas as pa
from pandera import Column, Check

# Example schema.
# Update column names and rules after inspecting
# the actual client purchase files.

purchase_schema = pa.DataFrameSchema(
    {
        "Purchase_Date": Column(
            pa.DateTime,
            nullable=False
        ),

        "Farmer_ID": Column(
            str,
            nullable=False,
            checks=Check(
                lambda x: x.str.strip().ne("")
            )
        ),

        "Quantity": Column(
            float,
            nullable=False,
            checks=Check.gt(0)
        ),

        "Rate": Column(
            float,
            nullable=False,
            checks=Check.ge(0)
        ),

        "Moisture": Column(
            float,
            nullable=True,
            checks=Check.in_range(0, 100)
        ),

        "Grade": Column(
            str,
            nullable=False
        ),

        "Amount": Column(
            float,
            nullable=False,
            checks=Check.ge(0)
        )
    },
    strict=False,
    coerce=True
)
