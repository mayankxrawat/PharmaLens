"""
generate_data.py
----------------
Generates a realistic, 100% SYNTHETIC pharmaceutical sales dataset for PharmaLens.
No real patient information or real commercial sales data is used.

The script creates ~750 base transactions across 12 months (2025), 5 fictional
products, 5 therapeutic areas, and 4 geographical regions, then intentionally
injects controlled data quality issues (duplicates, missing values, inconsistent
text formatting, negative/zero units, and revenue calculation mismatches) so
that clean_data.py can demonstrate a realistic data cleaning pipeline.
"""

import os
import random
from datetime import datetime, timedelta
import pandas as pd

# Set a fixed random seed so the generated dataset is reproducible every run
RANDOM_SEED = 42
random.seed(RANDOM_SEED)

# Define 5 fictional pharmaceutical products, their therapeutic areas, and unit prices (USD)
PRODUCTS = [
    {"Product_Name": "OncoVex", "Therapeutic_Area": "Oncology", "Unit_Price": 1250.00, "min_units": 5, "max_units": 35},
    {"Product_Name": "ImmunoShield", "Therapeutic_Area": "Immunology", "Unit_Price": 890.00, "min_units": 8, "max_units": 45},
    {"Product_Name": "CardioPulse", "Therapeutic_Area": "Cardiology", "Unit_Price": 320.00, "min_units": 20, "max_units": 95},
    {"Product_Name": "GlucoBalance", "Therapeutic_Area": "Diabetes", "Unit_Price": 185.00, "min_units": 30, "max_units": 130},
    {"Product_Name": "AeroBreathe", "Therapeutic_Area": "Respiratory", "Unit_Price": 240.00, "min_units": 15, "max_units": 85},
]

# Define 4 geographical regions with realistic sales weights and fictional sales reps
REGIONS = {
    "North America": {
        "weight": 0.36,
        "reps": ["Alex Morgan", "Priya Nair", "Daniel Brooks"],
    },
    "Europe": {
        "weight": 0.28,
        "reps": ["Elena Rostova", "Lucas Weber", "Claire Moreau"],
    },
    "Asia-Pacific": {
        "weight": 0.22,
        "reps": ["Kenji Tanaka", "Mei Lin", "Arjun Mehta"],
    },
    "Latin America": {
        "weight": 0.14,
        "reps": ["Sofia Alvarez", "Mateo Silva", "Camila Torres"],
    },
}

# Monthly seasonality multipliers so sales trends look realistic across 12 months
MONTHLY_MULTIPLIER = {
    1: 0.88, 2: 0.90, 3: 0.98, 4: 0.95,
    5: 1.00, 6: 1.06, 7: 0.97, 8: 0.94,
    9: 1.05, 10: 1.10, 11: 1.14, 12: 1.20,
}


def generate_synthetic_data(num_records: int = 750) -> pd.DataFrame:
    """Create base synthetic pharmaceutical sales records and inject controlled quality issues."""
    start_date = datetime(2025, 1, 1)
    region_names = list(REGIONS.keys())
    region_weights = [REGIONS[r]["weight"] for r in region_names]

    records = []
    for idx in range(1, num_records + 1):
        txn_id = f"TXN-{1000 + idx}"

        # Pick a random date in 2025 (365 days)
        random_day = random.randint(0, 364)
        txn_date = start_date + timedelta(days=random_day)
        month_factor = MONTHLY_MULTIPLIER[txn_date.month]

        # Pick product and region
        product = random.choice(PRODUCTS)
        region = random.choices(region_names, weights=region_weights, k=1)[0]
        rep = random.choice(REGIONS[region]["reps"])

        # Calculate realistic units sold with slight monthly seasonality
        base_units = random.randint(product["min_units"], product["max_units"])
        units_sold = max(1, int(round(base_units * month_factor)))
        unit_price = product["Unit_Price"]
        revenue = round(units_sold * unit_price, 2)

        records.append({
            "Transaction_ID": txn_id,
            "Date": txn_date.strftime("%Y-%m-%d"),
            "Product_Name": product["Product_Name"],
            "Therapeutic_Area": product["Therapeutic_Area"],
            "Region": region,
            "Sales_Representative": rep,
            "Units_Sold": units_sold,
            "Unit_Price": unit_price,
            "Revenue": revenue,
        })

    df = pd.DataFrame(records)

    # -------------------------------------------------------------------------
    # Introduce controlled data quality issues for cleaning demonstration
    # -------------------------------------------------------------------------

    # 1. Inconsistent text formatting (extra spaces, wrong casing) on 20 rows
    messy_indices = random.sample(range(len(df)), 20)
    for i, row_idx in enumerate(messy_indices):
        if i % 3 == 0:
            df.loc[row_idx, "Product_Name"] = f"  {df.loc[row_idx, 'Product_Name'].lower()} "
            df.loc[row_idx, "Region"] = df.loc[row_idx, "Region"].upper()
        elif i % 3 == 1:
            df.loc[row_idx, "Therapeutic_Area"] = f"{df.loc[row_idx, 'Therapeutic_Area'].lower()}  "
            df.loc[row_idx, "Sales_Representative"] = f"  {df.loc[row_idx, 'Sales_Representative'].lower()}"
        else:
            df.loc[row_idx, "Region"] = f" {df.loc[row_idx, 'Region'].lower()} "

    # 2. Missing values:
    #    - 8 missing Units_Sold
    #    - 6 missing Sales_Representative
    #    - 6 missing Revenue
    missing_units_idx = random.sample(range(len(df)), 8)
    df.loc[missing_units_idx, "Units_Sold"] = None

    missing_rep_idx = random.sample(range(len(df)), 6)
    df.loc[missing_rep_idx, "Sales_Representative"] = None

    missing_rev_idx = random.sample(range(len(df)), 6)
    df.loc[missing_rev_idx, "Revenue"] = None

    # 3. Invalid numerical values (negative or zero Units_Sold) on 7 rows
    available_idx = [i for i in range(len(df)) if i not in missing_units_idx]
    invalid_units_idx = random.sample(available_idx, 7)
    for i, row_idx in enumerate(invalid_units_idx):
        df.loc[row_idx, "Units_Sold"] = -10 if i < 4 else 0

    # 4. Revenue calculation mismatches on 5 valid rows
    valid_rev_idx = [i for i in available_idx if i not in invalid_units_idx and i not in missing_rev_idx]
    mismatch_idx = random.sample(valid_rev_idx, 5)
    for row_idx in mismatch_idx:
        df.loc[row_idx, "Revenue"] = round(df.loc[row_idx, "Revenue"] * 0.75, 2)

    # 5. Exact duplicate records (12 duplicate rows appended)
    duplicates = df.sample(n=12, random_state=RANDOM_SEED)
    df = pd.concat([df, duplicates], ignore_index=True)

    return df


def main():
    """Generate and save the raw synthetic dataset to data/raw_pharma_data.csv."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    output_path = os.path.join(base_dir, "data", "raw_pharma_data.csv")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    df_raw = generate_synthetic_data(num_records=750)
    df_raw.to_csv(output_path, index=False)

    print("=" * 60)
    print("PharmaLens - Synthetic Dataset Generated")
    print("=" * 60)
    print(f"Note: 100% synthetic data (no real patient or commercial data).")
    print(f"Saved to : {output_path}")
    print(f"Rows     : {len(df_raw)}")
    print(f"Columns  : {list(df_raw.columns)}")
    print("=" * 60)


if __name__ == "__main__":
    main()
