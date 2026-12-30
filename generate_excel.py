"""
generate_excel.py
-----------------
Generates a formatted Excel workbook (outputs/PharmaLens_Analysis.xlsx)
using OpenPyXL and Pandas.

Sheets included:
1. Raw_Data         - Original synthetic dataset
2. Cleaned_Data     - Processed, validated dataset
3. Sales_Summary    - Product-wise and Region-wise summary tables + Bar Chart
4. Monthly_Analysis - Monthly revenue, units sold, and MoM growth + Line Chart
5. Data_Quality     - Data cleaning and validation report
"""

import os
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, LineChart, Reference


# Consistent blue color palette matching the PharmaLens brand
HEADER_FILL = PatternFill(start_color="1E3A8A", end_color="1E3A8A", fill_type="solid")
SUBHEADER_FILL = PatternFill(start_color="DBEAFE", end_color="DBEAFE", fill_type="solid")
HIGHLIGHT_FILL = PatternFill(start_color="EFF6FF", end_color="EFF6FF", fill_type="solid")
HEADER_FONT = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
TITLE_FONT = Font(name="Calibri", size=14, bold=True, color="1E3A8A")
SECTION_FONT = Font(name="Calibri", size=11, bold=True, color="1E3A8A")
BOLD_FONT = Font(name="Calibri", size=11, bold=True, color="111827")
REGULAR_FONT = Font(name="Calibri", size=11, color="111827")

THIN_BORDER = Border(
    left=Side(style="thin", color="D1D5DB"),
    right=Side(style="thin", color="D1D5DB"),
    top=Side(style="thin", color="D1D5DB"),
    bottom=Side(style="thin", color="D1D5DB"),
)


def style_table_header(ws, row_idx: int, start_col: int, end_col: int) -> None:
    """Apply dark blue header styling to a row range."""
    for col in range(start_col, end_col + 1):
        cell = ws.cell(row=row_idx, column=col)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = THIN_BORDER


def write_dataframe_to_sheet(ws, df: pd.DataFrame, start_row: int = 1, start_col: int = 1) -> int:
    """Write a DataFrame (headers + rows) to a worksheet and return the last row index."""
    # Write headers
    for c_idx, col_name in enumerate(df.columns, start=start_col):
        ws.cell(row=start_row, column=c_idx, value=col_name)
    style_table_header(ws, start_row, start_col, start_col + len(df.columns) - 1)

    # Write data rows
    for r_offset, row_values in enumerate(df.itertuples(index=False, name=None), start=1):
        curr_row = start_row + r_offset
        for c_offset, val in enumerate(row_values):
            cell = ws.cell(row=curr_row, column=start_col + c_offset, value=val)
            cell.font = REGULAR_FONT
            cell.border = THIN_BORDER

            col_name = str(df.columns[c_offset]).lower()
            if any(k in col_name for k in ["revenue", "price", "avg_"]):
                cell.number_format = "$#,##0.00"
            elif any(k in col_name for k in ["units", "count", "transactions"]):
                cell.number_format = "#,##0"
            elif "pct" in col_name or "share" in col_name or "growth" in col_name:
                cell.number_format = "0.00\"%\""

    return start_row + len(df)


def auto_fit_columns(ws, min_width: int = 12, max_width: int = 42) -> None:
    """Adjust column widths based on cell content length."""
    for col in ws.columns:
        col_letter = get_column_letter(col[0].column)
        max_len = 0
        for cell in col:
            val_str = str(cell.value) if cell.value is not None else ""
            if len(val_str) > max_len:
                max_len = len(val_str)
        ws.column_dimensions[col_letter].width = max(min_width, min(max_len + 4, max_width))


def build_excel_workbook(
    raw_path: str,
    cleaned_path: str,
    report_path: str,
    output_excel_path: str,
) -> None:
    """Build and format the complete PharmaLens_Analysis.xlsx workbook."""
    df_raw = pd.read_csv(raw_path)
    df_clean = pd.read_csv(cleaned_path)
    df_quality = pd.read_csv(report_path)

    # Parse Date for monthly grouping
    df_clean["Date_dt"] = pd.to_datetime(df_clean["Date"])
    df_clean["Month"] = df_clean["Date_dt"].dt.strftime("%Y-%m")

    wb = Workbook()
    # Remove the default blank sheet
    wb.remove(wb.active)

    # -------------------------------------------------------------------------
    # Sheet 1: Raw_Data
    # -------------------------------------------------------------------------
    ws_raw = wb.create_sheet(title="Raw_Data")
    write_dataframe_to_sheet(ws_raw, df_raw, start_row=1, start_col=1)
    ws_raw.freeze_panes = "A2"
    auto_fit_columns(ws_raw)

    # -------------------------------------------------------------------------
    # Sheet 2: Cleaned_Data (Pivot-Table ready)
    # -------------------------------------------------------------------------
    ws_clean = wb.create_sheet(title="Cleaned_Data")
    clean_export = df_clean.drop(columns=["Date_dt", "Month"])
    write_dataframe_to_sheet(ws_clean, clean_export, start_row=1, start_col=1)
    ws_clean.freeze_panes = "A2"
    auto_fit_columns(ws_clean)

    # -------------------------------------------------------------------------
    # Sheet 3: Sales_Summary (Product & Region Summaries + Bar Chart)
    # -------------------------------------------------------------------------
    ws_summary = wb.create_sheet(title="Sales_Summary")
    ws_summary["A1"] = "PharmaLens - Sales Summary (Synthetic Data)"
    ws_summary["A1"].font = TITLE_FONT

    # Product Summary
    ws_summary["A3"] = "Product-Wise Performance"
    ws_summary["A3"].font = SECTION_FONT

    product_summary = (
        df_clean.groupby(["Product_Name", "Therapeutic_Area"], as_index=False)
        .agg(
            Transactions=("Transaction_ID", "count"),
            Total_Units=("Units_Sold", "sum"),
            Total_Revenue=("Revenue", "sum"),
        )
        .sort_values("Total_Revenue", ascending=False)
    )
    total_rev = product_summary["Total_Revenue"].sum()
    product_summary["Revenue_Share_Pct"] = (product_summary["Total_Revenue"] / total_rev * 100).round(2)

    last_prod_row = write_dataframe_to_sheet(ws_summary, product_summary, start_row=4, start_col=1)

    # Highlight top-performing product row
    for col in range(1, len(product_summary.columns) + 1):
        ws_summary.cell(row=5, column=col).fill = HIGHLIGHT_FILL
        ws_summary.cell(row=5, column=col).font = BOLD_FONT

    # Region Summary below Product Summary
    region_start_row = last_prod_row + 3
    ws_summary.cell(row=region_start_row - 1, column=1, value="Region-Wise Performance").font = SECTION_FONT

    region_summary = (
        df_clean.groupby("Region", as_index=False)
        .agg(
            Transactions=("Transaction_ID", "count"),
            Total_Units=("Units_Sold", "sum"),
            Total_Revenue=("Revenue", "sum"),
        )
        .sort_values("Total_Revenue", ascending=False)
    )
    region_summary["Revenue_Share_Pct"] = (region_summary["Total_Revenue"] / total_rev * 100).round(2)

    last_reg_row = write_dataframe_to_sheet(ws_summary, region_summary, start_row=region_start_row, start_col=1)

    # Highlight top-performing region row
    for col in range(1, len(region_summary.columns) + 1):
        ws_summary.cell(row=region_start_row + 1, column=col).fill = HIGHLIGHT_FILL
        ws_summary.cell(row=region_start_row + 1, column=col).font = BOLD_FONT

    # Add Bar Chart for Product Revenue
    bar_chart = BarChart()
    bar_chart.type = "col"
    bar_chart.title = "Total Revenue by Product"
    bar_chart.y_axis.title = "Revenue (USD)"
    bar_chart.x_axis.title = "Product"
    bar_chart.style = 10

    data_ref = Reference(ws_summary, min_col=5, min_row=4, max_row=last_prod_row)
    cats_ref = Reference(ws_summary, min_col=1, min_row=5, max_row=last_prod_row)
    bar_chart.add_data(data_ref, titles_from_data=True)
    bar_chart.set_categories(cats_ref)
    bar_chart.legend = None
    bar_chart.width = 16
    bar_chart.height = 9
    ws_summary.add_chart(bar_chart, "H4")

    auto_fit_columns(ws_summary)

    # -------------------------------------------------------------------------
    # Sheet 4: Monthly_Analysis (Monthly Trends + Line Chart)
    # -------------------------------------------------------------------------
    ws_monthly = wb.create_sheet(title="Monthly_Analysis")
    ws_monthly["A1"] = "PharmaLens - Monthly Sales Analysis (2025)"
    ws_monthly["A1"].font = TITLE_FONT

    monthly_df = (
        df_clean.groupby("Month", as_index=False)
        .agg(
            Transactions=("Transaction_ID", "count"),
            Total_Units=("Units_Sold", "sum"),
            Monthly_Revenue=("Revenue", "sum"),
        )
        .sort_values("Month")
    )
    monthly_df["MoM_Growth_Pct"] = (monthly_df["Monthly_Revenue"].pct_change() * 100).round(2).fillna(0.0)

    last_month_row = write_dataframe_to_sheet(ws_monthly, monthly_df, start_row=3, start_col=1)

    # Highlight peak revenue month
    peak_idx = monthly_df["Monthly_Revenue"].idxmax()
    peak_excel_row = 4 + list(monthly_df.index).index(peak_idx)
    for col in range(1, len(monthly_df.columns) + 1):
        ws_monthly.cell(row=peak_excel_row, column=col).fill = SUBHEADER_FILL
        ws_monthly.cell(row=peak_excel_row, column=col).font = BOLD_FONT

    # Add Line Chart for Monthly Revenue
    line_chart = LineChart()
    line_chart.title = "Monthly Revenue Trend (2025)"
    line_chart.y_axis.title = "Revenue (USD)"
    line_chart.x_axis.title = "Month"
    line_chart.style = 10

    m_data_ref = Reference(ws_monthly, min_col=4, min_row=3, max_row=last_month_row)
    m_cats_ref = Reference(ws_monthly, min_col=1, min_row=4, max_row=last_month_row)
    line_chart.add_data(m_data_ref, titles_from_data=True)
    line_chart.set_categories(m_cats_ref)
    line_chart.legend = None
    line_chart.width = 18
    line_chart.height = 10
    ws_monthly.add_chart(line_chart, "G3")

    auto_fit_columns(ws_monthly)

    # -------------------------------------------------------------------------
    # Sheet 5: Data_Quality
    # -------------------------------------------------------------------------
    ws_quality = wb.create_sheet(title="Data_Quality")
    ws_quality["A1"] = "PharmaLens - Data Quality & Cleaning Report"
    ws_quality["A1"].font = TITLE_FONT

    last_q_row = write_dataframe_to_sheet(ws_quality, df_quality, start_row=3, start_col=1)
    # Highlight Final Cleaned Record Count row
    for col in range(1, len(df_quality.columns) + 1):
        ws_quality.cell(row=last_q_row, column=col).fill = SUBHEADER_FILL
        ws_quality.cell(row=last_q_row, column=col).font = BOLD_FONT

    auto_fit_columns(ws_quality, max_width=55)

    os.makedirs(os.path.dirname(output_excel_path), exist_ok=True)
    wb.save(output_excel_path)


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    raw_path = os.path.join(base_dir, "data", "raw_pharma_data.csv")
    cleaned_path = os.path.join(base_dir, "data", "cleaned_pharma_data.csv")
    report_path = os.path.join(base_dir, "data", "data_quality_report.csv")
    output_excel_path = os.path.join(base_dir, "outputs", "PharmaLens_Analysis.xlsx")

    build_excel_workbook(raw_path, cleaned_path, report_path, output_excel_path)
    print(f"Excel workbook successfully generated: {output_excel_path}")


if __name__ == "__main__":
    main()
