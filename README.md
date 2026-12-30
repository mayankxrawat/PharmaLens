# PharmaLens — Pharmaceutical Market Analytics Dashboard

**PharmaLens** is a beginner-friendly, end-to-end pharmaceutical sales analytics portfolio project built for an **Associate Analyst (Analytics Trainee)** role. It demonstrates practical, local-first data analytics workflows using **Python, Pandas, SQLite, SQL, OpenPyXL, Plotly, and Streamlit**.

> **Disclaimer:** All data in this project is **100% synthetic** and generated programmatically for educational and portfolio demonstration purposes. It does not represent real patient information, real pharmaceutical brands, or actual market performance.

---

## 1. Problem Statement

Pharmaceutical commercial teams track product performance across multiple therapeutic areas, geographical regions, and months. However, raw sales exports often contain formatting inconsistencies, duplicate entries, missing fields, and calculation errors. Without a structured cleaning, querying, and reporting pipeline, analysts spend too much time fixing spreadsheets instead of answering business questions.

**PharmaLens** solves this by providing a simple, reproducible pipeline that:
1. Generates and cleans raw sales data.
2. Stores validated data in a SQLite database for structured SQL analysis.
3. Produces a formatted, Pivot-Table-ready Excel deliverable (`PharmaLens_Analysis.xlsx`).
4. Visualizes KPIs, trends, and automated business insights in an interactive Streamlit dashboard.

---

## 2. Objectives

- Demonstrate practical **data cleaning and validation** using Python & Pandas.
- Write clean, business-oriented **SQL queries** in SQLite.
- Build a formatted **Excel workbook** with summary tables and embedded charts.
- Create an interactive, minimal **Streamlit + Plotly dashboard** with dynamic filters and automated insights.
- Keep the codebase simple, modular, and easy to explain in an interview.

---

## 3. Technology Stack

| Tool | Purpose |
| :--- | :--- |
| **Python** | Core programming language for data generation, cleaning, and orchestration |
| **Pandas** | Data loading, cleaning, validation, aggregation, and transformation |
| **SQLite** | Lightweight local relational database for SQL analysis |
| **OpenPyXL** | Automated generation and styling of the Excel deliverable |
| **Plotly** | Interactive charts (line, bar, donut) |
| **Streamlit** | Web-based interactive analytics dashboard |

---

## 4. Dataset Description

The synthetic dataset (`data/raw_pharma_data.csv` → `data/cleaned_pharma_data.csv`) simulates **12 months (2025)** of pharmaceutical sales transactions across **5 fictional products**, **5 therapeutic areas**, and **4 geographical regions**.

| Column | Description |
| :--- | :--- |
| `Transaction_ID` | Unique transaction identifier (e.g., `TXN-1001`) |
| `Date` | Transaction date (`YYYY-MM-DD`) |
| `Product_Name` | `OncoVex`, `ImmunoShield`, `CardioPulse`, `GlucoBalance`, `AeroBreathe` |
| `Therapeutic_Area` | `Oncology`, `Immunology`, `Cardiology`, `Diabetes`, `Respiratory` |
| `Region` | `North America`, `Europe`, `Asia-Pacific`, `Latin America` |
| `Sales_Representative` | Assigned regional sales representative |
| `Units_Sold` | Number of units sold in the transaction |
| `Unit_Price` | Price per unit (USD) |
| `Revenue` | Total transaction revenue (`Units_Sold × Unit_Price`) |

---

## 5. Data Cleaning Methodology (`clean_data.py`)

The raw dataset intentionally includes controlled quality issues. `clean_data.py` performs:
1. **Missing Value Inspection:** Counts missing cells across all columns.
2. **Duplicate Removal:** Identifies and drops exact duplicate rows.
3. **Text Standardization:** Strips extra whitespace and normalizes casing for `Product_Name`, `Therapeutic_Area`, `Region`, and `Sales_Representative`.
4. **Missing Value Handling:** Imputes missing `Sales_Representative` values as `"Unassigned"` and removes rows missing critical `Units_Sold` or `Unit_Price`.
5. **Numerical Validation:** Drops invalid transactions where `Units_Sold <= 0` or `Unit_Price <= 0`.
6. **Revenue Verification:** Recalculates `Revenue` wherever it is missing or differs from `Units_Sold * Unit_Price`.
7. **Quality Reporting:** Saves `data/data_quality_report.csv` summarizing every cleaning step.

---

## 6. SQL Analysis (`database.py` & `analysis.sql`)

`database.py` loads `cleaned_pharma_data.csv` into a local SQLite database (`pharmalens.db`, table `pharma_sales`) and executes **10 analytical queries** from `analysis.sql`:
1. Total Revenue
2. Total Units Sold
3. Revenue by Product
4. Revenue by Therapeutic Area (with % share)
5. Monthly Revenue
6. Region-Wise Sales Performance
7. Top 5 Performing Products
8. Average Product Revenue
9. Monthly Revenue Growth (using `WITH` CTE + `LAG()` window function)
10. Best-Performing Region

---

## 7. Dashboard Features (`app.py`)

- **Overview KPI Cards:** Total Revenue, Total Units Sold, Number of Products, Number of Regions.
- **Interactive Sidebar Filters:** Date Range, Product, Region, and Therapeutic Area (all charts and KPIs update dynamically).
- **Sales Trends:** Monthly revenue line chart, monthly units sold bar chart, and Month-over-Month (MoM) growth comparison.
- **Product Performance:** Revenue by product, therapeutic area comparison, and top-performing products table.
- **Regional Analysis:** Region-wise revenue bar chart, sales contribution donut chart, and best-performing region callout.
- **Business Insights:** Automatically computes 4 plain-English insights from the currently filtered dataset.

### Example Business Insights
- *Top Product:* **OncoVex** leads all products in total revenue.
- *Best-Performing Region:* **North America** contributes the largest share of total sales.
- *Peak Sales Month:* **2025-12** recorded the highest monthly revenue.
- *Leading Therapeutic Area:* **Oncology** generates the highest revenue share.

---

## 8. Installation & How to Run

### Prerequisites
- Python 3.10+ installed locally

### Step 1: Install Dependencies
```bash
cd PharmaLens
pip install -r requirements.txt
```

### Step 2: Run the Data Pipeline (in order)
```bash
python generate_data.py
python clean_data.py
python database.py
python generate_excel.py
```

### Step 3: Launch the Streamlit Dashboard
```bash
streamlit run app.py
```
Then open the local URL shown in the terminal (typically `http://localhost:8501`).

---

## 9. Project Structure

```
PharmaLens/
│
├── app.py                     # Streamlit interactive dashboard
├── generate_data.py           # Synthetic dataset generator
├── clean_data.py              # Data cleaning & quality report script
├── database.py                # SQLite loader & SQL query runner
├── generate_excel.py          # Formatted Excel workbook generator
├── analysis.sql               # 10 documented SQL analytical queries
│
├── data/
│   ├── raw_pharma_data.csv
│   ├── cleaned_pharma_data.csv
│   └── data_quality_report.csv
│
├── outputs/
│   └── PharmaLens_Analysis.xlsx
│
├── requirements.txt
├── README.md
├── USER_GUIDE.md
├── INTERVIEW_PREPARATION.md
├── CONCEPTS_AND_TECH_STACK.md
└── .gitignore
```

---

## 10. Project Limitations

- **Synthetic Data:** Numbers and seasonality are simulated rather than sourced from real IQVIA/claims/ERP feeds.
- **Gross vs. Net Revenue:** The model uses list price (`Units_Sold * Unit_Price`) and does not simulate rebates, payer discounts, or gross-to-net adjustments.
- **Single-Table Schema:** Uses a flat `pharma_sales` table for simplicity rather than a multi-table star schema.
- **Local Execution:** Designed for local portfolio demonstration without user authentication or cloud deployment.
