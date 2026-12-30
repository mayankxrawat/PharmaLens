# PharmaLens — Complete User Guide

This guide walks you through setting up, running, and exploring every part of the **PharmaLens** project—from generating raw synthetic data to presenting the interactive dashboard and Excel workbook.

---

## 1. Prerequisites & Environment Setup

1. Make sure **Python 3.10+** is installed on your machine.
2. Open a terminal (PowerShell or Command Prompt) and navigate to the `PharmaLens` folder:
   ```powershell
   cd "c:\Users\mayan\Desktop\blue matter\PharmaLens"
   ```
3. *(Recommended)* Create and activate a virtual environment, or use your local Python directly:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
4. Install the required libraries:
   ```powershell
   pip install -r requirements.txt
   ```

---

## 2. Running the Complete Pipeline (Step-by-Step)

Run the scripts in the following order. Each step builds on the output of the previous one.

### Step 1: Generate the Raw Synthetic Dataset
```powershell
python generate_data.py
```
- **What it does:** Creates `data/raw_pharma_data.csv` with 750 base transactions + 12 duplicate rows (762 total raw records) across 12 months of 2025, 5 fictional products, 5 therapeutic areas, and 4 regions.
- **Why it matters:** Intentionally injects realistic data quality issues (missing values, duplicates, casing/spacing errors, negative/zero units, and revenue mismatches) so you can demonstrate data cleaning.

### Step 2: Clean & Validate the Data
```powershell
python clean_data.py
```
- **What it does:** Reads `data/raw_pharma_data.csv`, removes duplicates, fixes text formatting, handles missing values, validates `Units_Sold > 0` and `Unit_Price > 0`, recalculates mismatched `Revenue`, and exports:
  - `data/cleaned_pharma_data.csv`
  - `data/data_quality_report.csv`
- **Console output:** Prints a clean summary table showing how many raw records, duplicates, missing values, and invalid records were found and handled.

### Step 3: Load into SQLite & Run SQL Queries
```powershell
python database.py
```
- **What it does:**
  1. Creates a local SQLite database file (`pharmalens.db`).
  2. Loads `data/cleaned_pharma_data.csv` into the `pharma_sales` table.
  3. Executes all 10 analytical queries from `analysis.sql` and prints each result table to your terminal.

### Step 4: Generate the Excel Deliverable
```powershell
python generate_excel.py
```
- **What it does:** Builds `outputs/PharmaLens_Analysis.xlsx` with 5 formatted worksheets:
  1. `Raw_Data`
  2. `Cleaned_Data`
  3. `Sales_Summary` (Product & Region summaries + Bar Chart)
  4. `Monthly_Analysis` (Monthly revenue, units, MoM growth % + Line Chart)
  5. `Data_Quality` (Data cleaning report)

### Step 5: Launch the Interactive Dashboard
```powershell
streamlit run app.py
```
- **What it does:** Starts a local web server and opens the **PharmaLens** dashboard in your browser (usually at `http://localhost:8501`).
- Press `Ctrl + C` in the terminal when you want to stop the dashboard.

---

## 3. How to Use the Streamlit Dashboard

1. **Sidebar Filters (Left Panel):**
   - **Date Range:** Narrow down to a specific quarter, month, or custom date window.
   - **Product:** Compare one or multiple products (e.g., `OncoVex` vs `ImmunoShield`).
   - **Region:** Focus on specific territories (e.g., `North America` and `Europe`).
   - **Therapeutic Area:** Filter by disease/therapeutic segment.
   - Every KPI card, chart, table, and business insight updates automatically when you change any filter.

2. **Dashboard Sections:**
   - **Overview:** High-level KPI cards (Total Revenue, Total Units Sold, Number of Products, Number of Regions).
   - **Sales Trends:** Monthly revenue line chart, monthly units sold bar chart, and Month-over-Month (MoM) revenue growth % chart.
   - **Product Performance:** Revenue by product (colored by therapeutic area), horizontal therapeutic area comparison, and a formatted product summary table.
   - **Regional Analysis:** Best-performing region highlight banner, region-wise revenue bar chart, and sales contribution donut chart.
   - **Business Insights:** 4 automatically calculated, plain-English observations summarizing the top product, best region, peak month, and leading therapeutic area for the current filter selection.

---

## 4. How to Use the Excel Workbook (`PharmaLens_Analysis.xlsx`)

1. Open `outputs/PharmaLens_Analysis.xlsx` in Microsoft Excel or LibreOffice Calc.
2. Review `Data_Quality` first to see the audit trail of raw vs. cleaned records.
3. Check `Sales_Summary` and `Monthly_Analysis` for ready-to-present tables and charts.
4. **Creating Your Own Pivot Table (Great for Interviews!):**
   - Go to the `Cleaned_Data` sheet and click any cell inside the table (e.g., `A1`).
   - Click **Insert → PivotTable** in Excel.
   - Try dragging `Region` to **Rows**, `Therapeutic_Area` to **Columns**, and `Revenue` to **Values** (Sum) to build a custom cross-tabulation in seconds.

---

## 5. Troubleshooting

- **`FileNotFoundError` when running `clean_data.py` or `database.py`:** Make sure you ran `generate_data.py` and `clean_data.py` first, and that your terminal is inside the `PharmaLens` folder.
- **`streamlit` is not recognized:** Run `python -m streamlit run app.py` instead of `streamlit run app.py`.
- **Port 8501 already in use:** Run `python -m streamlit run app.py --server.port 8502`.
