"""
clean_data.py
-------------
Beginner-friendly data cleaning and validation pipeline for PharmaLens.

Steps performed:
1. Load the raw CSV dataset (data/raw_pharma_data.csv).
2. Inspect and count missing values.
3. Identify and remove duplicate records.
4. Standardize inconsistent text formatting (spaces and capitalization).
5. Validate numerical columns (Units_Sold > 0, Unit_Price > 0).
6. Check and fix Revenue calculations (Units_Sold * Unit_Price).
7. Handle missing values appropriately.
8. Export the cleaned dataset (data/cleaned_pharma_data.csv) and a Data Quality Report.
"""

import os
import pandas as pd


# Canonical product names to fix casing inconsistencies like "oncovex" -> "OncoVex"
PRODUCT_NAME_MAP = {
    "oncovex": "OncoVex",
    "immunoshield": "ImmunoShield",
    "cardiopulse": "CardioPulse",
    "glucobalance": "GlucoBalance",
    "aerobreathe": "AeroBreathe",
}


def clean_pharma_data(raw_path: str, cleaned_path: str, report_path: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Clean raw pharmaceutical sales data and return (cleaned_df, quality_report_df).
    """
    # -------------------------------------------------------------------------
    # Step 1: Load the raw CSV dataset
    # -------------------------------------------------------------------------
    df = pd.read_csv(raw_path)
    total_raw_records = len(df)

    # -------------------------------------------------------------------------
    # Step 2: Check missing values in the raw dataset
    # -------------------------------------------------------------------------
    missing_counts = df.isnull().sum()
    total_missing_cells = int(missing_counts.sum())
    rows_with_missing_units = int(df["Units_Sold"].isnull().sum())
    rows_with_missing_rep = int(df["Sales_Representative"].isnull().sum())
    rows_with_missing_revenue = int(df["Revenue"].isnull().sum())

    # -------------------------------------------------------------------------
    # Step 3: Identify and remove duplicate records
    # -------------------------------------------------------------------------
    duplicate_count = int(df.duplicated().sum())
    df = df.drop_duplicates().copy()

    # -------------------------------------------------------------------------
    # Step 4: Correct inconsistent text formatting
    # -------------------------------------------------------------------------
    text_columns = ["Product_Name", "Therapeutic_Area", "Region", "Sales_Representative"]
    formatting_fixes = 0

    for col in text_columns:
        # Convert non-null values to string, strip spaces, and track how many changed
        non_null_mask = df[col].notnull()
        original_vals = df.loc[non_null_mask, col].astype(str)

        if col == "Product_Name":
            cleaned_vals = original_vals.str.strip().str.lower().map(PRODUCT_NAME_MAP)
            # Fallback to title case if an unexpected product name appears
            cleaned_vals = cleaned_vals.fillna(original_vals.str.strip().str.title())
        elif col == "Region":
            # Preserve hyphenated "Asia-Pacific" properly
            cleaned_vals = (
                original_vals.str.strip()
                .str.title()
                .str.replace("Asia-Pacific", "Asia-Pacific", regex=False)
            )
        else:
            cleaned_vals = original_vals.str.strip().str.title()

        formatting_fixes += int((original_vals != cleaned_vals).sum())
        df.loc[non_null_mask, col] = cleaned_vals

    # -------------------------------------------------------------------------
    # Step 5: Handle missing values & validate numerical columns
    # -------------------------------------------------------------------------
    # Fill missing Sales_Representative with "Unassigned" so we don't lose valid sales
    df["Sales_Representative"] = df["Sales_Representative"].fillna("Unassigned")

    # Convert Date to datetime and drop rows with invalid dates if any
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    invalid_dates = int(df["Date"].isnull().sum())
    df = df.dropna(subset=["Date"])

    # Convert numeric columns safely
    df["Units_Sold"] = pd.to_numeric(df["Units_Sold"], errors="coerce")
    df["Unit_Price"] = pd.to_numeric(df["Unit_Price"], errors="coerce")
    df["Revenue"] = pd.to_numeric(df["Revenue"], errors="coerce")

    # Drop rows where Units_Sold is missing or <= 0 (cannot have valid sale without positive units)
    invalid_units_mask = df["Units_Sold"].isnull() | (df["Units_Sold"] <= 0)
    invalid_units_removed = int(invalid_units_mask.sum())
    df = df[~invalid_units_mask].copy()

    # Drop rows where Unit_Price is missing or <= 0
    invalid_price_mask = df["Unit_Price"].isnull() | (df["Unit_Price"] <= 0)
    invalid_price_removed = int(invalid_price_mask.sum())
    df = df[~invalid_price_mask].copy()

    # Cast Units_Sold to integer now that missing/invalid rows are removed
    df["Units_Sold"] = df["Units_Sold"].astype(int)

    # -------------------------------------------------------------------------
    # Step 6: Check and fix Revenue calculations (Revenue = Units_Sold * Unit_Price)
    # -------------------------------------------------------------------------
    expected_revenue = (df["Units_Sold"] * df["Unit_Price"]).round(2)
    revenue_mismatch_mask = df["Revenue"].isnull() | ((df["Revenue"] - expected_revenue).abs() > 0.01)
    revenue_fixed_count = int(revenue_mismatch_mask.sum())

    # Recalculate Revenue where missing or mismatched
    df.loc[revenue_mismatch_mask, "Revenue"] = expected_revenue[revenue_mismatch_mask]
    df["Revenue"] = df["Revenue"].round(2)

    # Sort cleanly by Date and Transaction_ID
    df = df.sort_values(["Date", "Transaction_ID"]).reset_index(drop=True)
    # Format Date back to YYYY-MM-DD string for clean CSV/SQLite storage
    df["Date"] = df["Date"].dt.strftime("%Y-%m-%d")

    final_cleaned_records = len(df)

    # -------------------------------------------------------------------------
    # Step 7: Build Data Quality Report
    # -------------------------------------------------------------------------
    report_rows = [
        {"Metric": "Total Raw Records", "Count": total_raw_records, "Action_Taken": "Loaded from raw_pharma_data.csv"},
        {"Metric": "Duplicate Records Identified", "Count": duplicate_count, "Action_Taken": "Removed exact duplicate rows"},
        {"Metric": "Missing Values Identified (Total Cells)", "Count": total_missing_cells, "Action_Taken": f"Units_Sold: {rows_with_missing_units}, Sales_Rep: {rows_with_missing_rep}, Revenue: {rows_with_missing_revenue}"},
        {"Metric": "Missing Sales_Representative Imputed", "Count": rows_with_missing_rep, "Action_Taken": "Filled with 'Unassigned'"},
        {"Metric": "Invalid / Missing Units_Sold Removed", "Count": invalid_units_removed, "Action_Taken": "Dropped rows with NaN or <= 0 units"},
        {"Metric": "Invalid / Missing Unit_Price Removed", "Count": invalid_price_removed, "Action_Taken": "Dropped rows with NaN or <= 0 price"},
        {"Metric": "Invalid Dates Removed", "Count": invalid_dates, "Action_Taken": "Dropped unparseable dates"},
        {"Metric": "Text Formatting Fixes", "Count": formatting_fixes, "Action_Taken": "Trimmed spaces and standardized casing"},
        {"Metric": "Revenue Calculations Fixed / Imputed", "Count": revenue_fixed_count, "Action_Taken": "Recalculated as Units_Sold * Unit_Price"},
        {"Metric": "Final Cleaned Record Count", "Count": final_cleaned_records, "Action_Taken": "Exported to cleaned_pharma_data.csv"},
    ]
    report_df = pd.DataFrame(report_rows)

    # -------------------------------------------------------------------------
    # Step 8: Export cleaned dataset and quality report
    # -------------------------------------------------------------------------
    os.makedirs(os.path.dirname(cleaned_path), exist_ok=True)
    df.to_csv(cleaned_path, index=False)
    report_df.to_csv(report_path, index=False)

    return df, report_df


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    raw_path = os.path.join(base_dir, "data", "raw_pharma_data.csv")
    cleaned_path = os.path.join(base_dir, "data", "cleaned_pharma_data.csv")
    report_path = os.path.join(base_dir, "data", "data_quality_report.csv")

    if not os.path.exists(raw_path):
        raise FileNotFoundError(f"Raw dataset not found at {raw_path}. Run generate_data.py first.")

    cleaned_df, report_df = clean_pharma_data(raw_path, cleaned_path, report_path)

    print("=" * 65)
    print("PharmaLens - Data Quality Report")
    print("=" * 65)
    for _, row in report_df.iterrows():
        print(f"{row['Metric']:<42} : {row['Count']:<5} ({row['Action_Taken']})")
    print("=" * 65)
    print(f"Cleaned dataset saved to : {cleaned_path}")
    print(f"Quality report saved to  : {report_path}")
    print(f"Cleaned preview shape    : {cleaned_df.shape}")


if __name__ == "__main__":
    main()
