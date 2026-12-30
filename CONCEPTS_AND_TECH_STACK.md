# PharmaLens — Concepts, Tech Stack Rationale & Scenario-Based Interview Q&A

This companion document explains **every core concept** used in **PharmaLens**, **why each technology was chosen**, and **scenario-based consulting/analytics interview questions with model answers**.

---

## 1. Tech Stack: What Was Used and Why

| Technology | What It Does in PharmaLens | Why We Chose It (Interview Talking Point) |
| :--- | :--- | :--- |
| **Python** | Orchestrates data generation, cleaning, database loading, and Excel export. | Industry-standard language for data analytics; readable, modular, and easy to automate. |
| **Pandas** | Reads CSVs, cleans messy text/nulls/duplicates, validates math, and aggregates KPIs. | Fastest way to manipulate tabular data in Python; directly mirrors SQL `GROUP BY` and Excel Pivot operations in code. |
| **SQLite + SQL** | Stores `cleaned_pharma_data.csv` in `pharmalens.db` and runs 10 analytical queries (`analysis.sql`). | Zero-setup, serverless relational database built into Python; proves SQL fluency (aggregations, subqueries, CTEs, `LAG()`). |
| **OpenPyXL** | Generates `outputs/PharmaLens_Analysis.xlsx` with 5 sheets, styling, number formats, and charts. | Unlike basic `to_excel()`, OpenPyXL lets us deliver client-ready formatting and native Excel charts automatically. |
| **Plotly** | Renders interactive line, bar, and donut charts inside the dashboard. | Hover tooltips, zoom, and clean styling out of the box—much better for business exploration than static images. |
| **Streamlit** | Turns `app.py` into a responsive web dashboard with sidebar filters and KPI cards. | Lets an analyst build a clean, interactive BI-style app in pure Python without needing HTML/CSS/React. |

---

## 2. Every Important Concept Used in PharmaLens

1. **Synthetic Data & Reproducibility (`RANDOM_SEED = 42`):**
   Fixing a random seed ensures that every time someone runs `generate_data.py`, they get the exact same dataset—critical for debugging and reproducible analytics.
2. **ETL Pipeline (Extract, Transform, Load):**
   - *Extract:* Read `raw_pharma_data.csv`
   - *Transform:* Clean, standardize, and validate in `clean_data.py`
   - *Load:* Write `cleaned_pharma_data.csv` and load into SQLite (`pharmalens.db`)
3. **Data Quality Audit Trail:**
   Tracking raw count, duplicates removed, nulls handled, and final cleaned count in `data_quality_report.csv` ensures stakeholders trust the numbers.
4. **Imputation vs. Deletion:**
   - Non-critical text (`Sales_Representative`) → **Impute** with `"Unassigned"` so revenue is not lost.
   - Critical numeric (`Units_Sold <= 0` or `NaN`) → **Drop** so fake quantities don't corrupt KPIs.
5. **Derived Column Validation:**
   Never blindly trust pre-calculated totals (`Revenue`). Always recompute `Units_Sold * Unit_Price` and reconcile mismatches.
6. **Window Functions (`LAG()`) & CTEs (`WITH`):**
   Used in `analysis.sql` to calculate Month-over-Month (MoM) growth % without self-joins.
7. **Dynamic Filtering & Automated Insights:**
   In `app.py`, KPIs, charts, and English insights are computed on `filtered_df`, never hardcoded.

---

## 3. Scenario-Based Interview Questions & Model Answers

### Scenario 1: Discrepancy Between Dashboard and Excel
**Question:** *A Senior Consultant opens `PharmaLens_Analysis.xlsx` and notices Total Revenue is \$12.4M, but a stakeholder's raw CSV sum shows \$12.8M. How do you investigate and explain this?*
- **Answer:** First, check `Data_Quality` in the Excel workbook. Explain that the raw CSV contained duplicate rows, negative/zero unit errors, and miscalculated revenue rows. Show the exact reconciliation: `Raw Revenue - Duplicates - Invalid Rows ± Recalculated Revenue = Cleaned Revenue`. Transparency builds client trust.

### Scenario 2: High Volume vs. High Revenue Product
**Question:** *In PharmaLens, `GlucoBalance` sells far more units than `OncoVex`, yet `OncoVex` generates much higher revenue. A client asks why we shouldn't just push `GlucoBalance` harder. What do you say?*
- **Answer:** Distinguish between **volume** and **value**. `GlucoBalance` (\$185/unit) is a high-volume chronic therapy, whereas `OncoVex` (\$1,250/unit) is a high-value specialty oncology drug. Both play different strategic roles: `OncoVex` drives top-line revenue and margin, while `GlucoBalance` drives market footprint. I would analyze profitability and patient/prescriber reach before shifting commercial focus.

### Scenario 3: Missing Sales Representative Data
**Question:** *20% of transactions in a new region have missing `Sales_Representative` names. Should you delete those rows?*
- **Answer:** No! Deleting 20% of valid transactions would severely understate regional revenue and market share. Instead, impute missing reps as `"Unassigned"` (as we did in `clean_data.py`), keep the financial metrics intact, and flag the CRM data-entry gap to Sales Operations.

### Scenario 4: Sudden Month-over-Month Drop
**Question:** *Your MoM growth chart shows a -18% revenue drop in January compared to December. The client thinks something broke in the market. How do you respond?*
- **Answer:** Check seasonality first. In pharma, Q4 (especially December) often sees higher sales due to year-end stocking and insurance deductibles being met, followed by a natural Q1 reset in January. I would compare January against *last year's January* (Year-over-Year) and check if `Units_Sold` dropped across all regions or just one.

### Scenario 5: Stakeholder Requests a Custom Breakdown
**Question:** *During a live meeting, a partner asks: "Can you show me only Europe and Asia-Pacific for Oncology and Immunology in Q4?" How do you handle this?*
- **Answer:** In the **PharmaLens** Streamlit dashboard, I can use the sidebar filters (`Region`, `Therapeutic Area`, and `Date Range`) to isolate that exact slice in 5 seconds—and the KPI cards, charts, and Business Insights section will automatically recalculate for that view. For offline follow-up, I can also slice the `Cleaned_Data` tab in `PharmaLens_Analysis.xlsx` using an Excel Pivot Table.
