# PharmaLens — Interview Preparation Guide

This guide is designed to help you confidently explain **PharmaLens** in an **Associate Analyst (Analytics Trainee)** interview (such as at **Blue Matter Consulting**). Every answer is beginner-friendly, structured, and tied directly to the project.

---

## Part 1: Core Analytics Foundations (Must-Know Explanations)

### 1. Why Data Cleaning Matters
Raw data from CRM systems, ERP exports, or spreadsheets almost always contains duplicates, missing values, typos, and calculation errors. If you analyze dirty data, your KPIs will be wrong ("garbage in, garbage out"). For example, in PharmaLens, duplicate rows would inflate total revenue, and `"oncovex "` vs `"OncoVex"` would split one product into two separate rows in a groupby or Pivot Table.

### 2. Why SQL Is Useful in Analytics
SQL is the universal language for querying structured data stored in databases. Unlike Excel—which slows down on large datasets—SQL handles millions of rows cleanly, makes aggregations (`SUM`, `GROUP BY`) reproducible, and lets analysts join tables, filter cohorts, and compute window metrics like Month-over-Month growth (`LAG()`).

### 3. Why Excel Is Important for Analysts
Even when analysis starts in Python or SQL, business stakeholders, consultants, and clients want deliverables they can open, inspect, filter, and pivot themselves. Excel remains the standard for executive tables, financial models, ad-hoc Pivot Tables, and client-ready workbooks.

### 4. What KPIs Mean
**KPI** stands for **Key Performance Indicator**—a measurable value that shows how effectively a business is achieving its goals. In PharmaLens, our core KPIs are **Total Revenue**, **Total Units Sold**, **Number of Products**, and **Number of Regions**.

### 5. What Market Share Means
**Market Share** (or revenue share within a portfolio) is the percentage of total sales captured by a specific product, therapeutic area, or region:
$$\text{Market Share (\%)} = \frac{\text{Segment Revenue}}{\text{Total Revenue}} \times 100$$
For example, if North America generates \$4.5M out of \$12.0M total revenue, its revenue share is 37.5%.

### 6. How to Interpret Revenue Trends
When looking at a monthly revenue line chart:
- **Look at direction:** Is revenue growing, flat, or declining?
- **Look at seasonality:** Do Q4 months (Oct–Dec) spike while Q1 dips?
- **Compare Volume vs. Price:** Did revenue rise because more units were sold, or because high-priced Oncology drugs sold more?

### 7. How to Explain the Business Impact of an Observation
Use the **Observation → So What → Recommendation** framework:
- **Observation:** "North America generates ~36% of total revenue."
- **So What:** "Our commercial performance is heavily concentrated in one region, creating geographic dependency."
- **Recommendation:** "Protect North America account relationships while investigating growth levers in under-penetrated regions like Latin America."

---

## Part 2: 15 Questions About This Project

1. **Can you walk me through PharmaLens in 60 seconds?**
   *Answer:* PharmaLens is an end-to-end pharmaceutical sales analytics project. I generated a synthetic 12-month dataset with intentional quality issues, cleaned and validated it in Python/Pandas, loaded it into SQLite for 10 SQL analytical queries, exported a formatted 5-sheet Excel deliverable using OpenPyXL, and built an interactive Streamlit + Plotly dashboard with dynamic filters and automated business insights.

2. **Why did you use synthetic data instead of real data?**
   *Answer:* Real pharmaceutical sales and patient data are strictly confidential (HIPAA/GDPR and commercial NDAs). Synthetic data lets me demonstrate the exact same technical workflow safely and reproducibly.

3. **What data quality issues did you introduce and how did you fix them?**
   *Answer:* Exact duplicate rows (removed with `drop_duplicates()`), inconsistent casing/whitespace (standardized with `.str.strip()` and canonical mapping), missing `Sales_Representative` (filled with `"Unassigned"`), missing/negative/zero `Units_Sold` (dropped because a valid sale requires positive units), and mismatched `Revenue` (recalculated as `Units_Sold * Unit_Price`).

4. **Why did you drop rows with missing `Units_Sold` instead of filling them with the average?**
   *Answer:* Imputing `Units_Sold` with a mean can distort product-level revenue and create fake transaction quantities. Dropping invalid/missing unit rows preserves data integrity, and we documented the exact count in `data_quality_report.csv`.

5. **Why did you fill missing `Sales_Representative` with `"Unassigned"` instead of dropping those rows?**
   *Answer:* Those transactions still have valid `Product_Name`, `Region`, `Units_Sold`, and `Revenue`. Dropping them would understate total company revenue. Labeling them `"Unassigned"` keeps financial totals accurate while flagging the gap.

6. **How did you validate `Revenue`?**
   *Answer:* I computed `expected_revenue = (Units_Sold * Unit_Price).round(2)` and checked if the stored `Revenue` was missing or differed by more than \$0.01. Any mismatch was recalculated.

7. **How does `database.py` connect Python to SQL?**
   *Answer:* It uses Python's built-in `sqlite3` module and Pandas `to_sql()` to load `cleaned_pharma_data.csv` into a local `pharmalens.db` database, then reads `analysis.sql` and executes each query with `pd.read_sql_query()`.

8. **Why did you build both a Streamlit dashboard AND an Excel workbook?**
   *Answer:* Different stakeholders prefer different tools. Executives and commercial teams often want an interactive dashboard to explore filters, while analysts and consultants frequently want an Excel workbook (`PharmaLens_Analysis.xlsx`) they can audit and pivot offline.

9. **How do the Business Insights in `app.py` work?**
   *Answer:* They are not hardcoded. Whenever the user changes filters (Date, Product, Region, Therapeutic Area), `generate_business_insights(filtered_df)` recalculates the top product, top region, peak month, and leading therapeutic area directly from the filtered DataFrame.

10. **What happens in the dashboard if a user selects filters with zero matching rows?**
    *Answer:* `app.py` checks `if filtered_df.empty:` and displays a friendly `st.warning()` instead of crashing with an index error.

11. **Why is `Cleaned_Data` kept separate from `Raw_Data`?**
    *Answer:* Never overwrite raw data. Keeping `raw_pharma_data.csv` untouched ensures full auditability and reproducibility—you can always re-run `clean_data.py` from scratch.

12. **How did you make the Excel workbook Pivot-Table ready?**
    *Answer:* `Cleaned_Data` has a single header row, no merged cells, consistent data types (dates, integers, currency), and no blank summary rows mixed into the table.

13. **What is the most complex SQL query in `analysis.sql`?**
    *Answer:* Query 9 (Monthly Revenue Growth), which uses a Common Table Expression (`WITH monthly_totals`) and the `LAG()` window function to compare each month's revenue against the previous month.

14. **If you had more time, what would you add to PharmaLens?**
    *Answer:* I would add gross-to-net discount modeling, target-vs-actual quota tracking per sales rep, and a multi-table normalized schema (`products`, `regions`, `transactions`).

15. **What was the biggest lesson you learned building this project?**
    *Answer:* That data cleaning and validation take careful business judgment—deciding when to drop a row versus impute a value directly impacts downstream KPIs.

---

## Part 3: 10 Basic Pandas Questions

1. **What is a Pandas DataFrame?**  
   A 2D labeled data structure with rows and columns, similar to an Excel table or SQL table.
2. **How do you load and save CSV files in Pandas?**  
   `pd.read_csv("file.csv")` and `df.to_csv("file.csv", index=False)`.
3. **How do you check for missing values?**  
   `df.isnull().sum()` gives the count of missing (`NaN`) values per column.
4. **How do you remove duplicate rows?**  
   `df.drop_duplicates()`, optionally passing `subset=[...]` to check specific columns.
5. **What is the difference between `.fillna()` and `.dropna()`?**  
   `.fillna()` replaces missing values with a specified value (like `"Unassigned"`), while `.dropna()` removes rows/columns containing missing values.
6. **How do you clean messy text columns in Pandas?**  
   Using vectorized string methods like `df["col"].str.strip().str.title()`.
7. **What does `groupby()` do?**  
   It splits the data into groups based on one or more columns, applies an aggregation (`sum`, `mean`, `count`), and combines the results.
8. **How do you filter rows based on multiple conditions?**  
   Using `&` (AND) or `|` (OR) with parentheses around each condition, e.g., `df[(df["Region"] == "Europe") & (df["Units_Sold"] > 10)]`.
9. **What does `pd.to_datetime()` do?**  
   Converts date strings into `datetime64` objects so you can extract months (`.dt.month`), filter date ranges, and sort chronologically.
10. **What does `pct_change()` do?**  
    Calculates the percentage change between the current element and the prior element—used in PharmaLens for Month-over-Month revenue growth.

---

## Part 4: 10 SQL Questions Based on the Project

1. **How do you calculate total revenue in SQL?**  
   `SELECT ROUND(SUM(Revenue), 2) FROM pharma_sales;`
2. **What is the difference between `WHERE` and `HAVING`?**  
   `WHERE` filters individual rows *before* grouping; `HAVING` filters aggregated groups *after* `GROUP BY`.
3. **How did you extract the month from `Date` in SQLite?**  
   `SUBSTR(Date, 1, 7)` extracts `YYYY-MM` from `YYYY-MM-DD`.
4. **How do you calculate each region's percentage share of total revenue?**  
   Divide each region's `SUM(Revenue)` by a scalar subquery `(SELECT SUM(Revenue) FROM pharma_sales)` and multiply by `100.0`.
5. **Why multiply by `100.0` instead of `100` in SQLite?**  
   In SQLite, dividing two integers performs integer division. Using `100.0` forces floating-point division so percentages aren't truncated to `0`.
6. **How do you find the top-performing region?**  
   `GROUP BY Region`, `ORDER BY total_revenue DESC`, and `LIMIT 1`.
7. **What does `COUNT(*)` vs `SUM(Units_Sold)` tell us?**  
   `COUNT(*)` counts the number of transactions (orders), while `SUM(Units_Sold)` counts the total physical units sold.
8. **What is a CTE (`WITH` clause)?**  
   A Common Table Expression is a temporary named result set inside a query, making complex queries (like monthly growth) much easier to read.
9. **How does `LAG(monthly_revenue) OVER (ORDER BY month)` work?**  
   It looks at the previous row's `monthly_revenue` in chronological order without needing a self-join.
10. **How would you find products with average transaction revenue above \$10,000?**  
    `SELECT Product_Name, AVG(Revenue) FROM pharma_sales GROUP BY Product_Name HAVING AVG(Revenue) > 10000;`

---

## Part 5: 10 Excel Questions

1. **Why use `OpenPyXL` instead of just `df.to_excel()`?**  
   `OpenPyXL` allows full formatting—header colors, currency/percentage number formats, column widths, freeze panes, and embedded Excel charts.
2. **What is a Pivot Table and why is it useful?**  
   A Pivot Table summarizes large tables dynamically by dragging fields into Rows, Columns, and Values without writing formulas.
3. **What is the difference between `VLOOKUP` and `XLOOKUP`?**  
   `XLOOKUP` is newer, can search left or right, defaults to exact match, and doesn't break if columns are inserted.
4. **How do you format currency and percentages cleanly in Excel?**  
   Use `$#,##0.00` for currency and `0.00%` for percentages so numbers align cleanly and stay numeric for formulas.
5. **What does Freeze Panes do?**  
   Locks the header row (`A2`) so column names stay visible when scrolling down hundreds of rows.
6. **How do `SUMIFS` and `COUNTIFS` work?**  
   They sum or count cells that meet multiple criteria simultaneously (e.g., total revenue where `Region = "Europe"` AND `Product_Name = "OncoVex"`).
7. **Why should you avoid merged cells in raw/cleaned data sheets?**  
   Merged cells break sorting, filtering, and Pivot Tables.
8. **What is Conditional Formatting?**  
   Automatically highlights cells based on rules (e.g., highlighting negative MoM growth in red or top revenue in blue).
9. **Why include a `Data_Quality` tab in an Excel deliverable?**  
   It builds trust with stakeholders by transparently showing how raw data was cleaned and reconciled.
10. **How would you check if `Revenue` in Excel matches `Units_Sold * Unit_Price`?**  
    Add a helper column `=IF(ABS(I2 - G2*H2) > 0.01, "Mismatch", "OK")`.

---

## Part 6: 5 Pharmaceutical Market Analytics Questions

1. **What is a Therapeutic Area (TA)?**  
   A medical specialty or disease category that a drug treats (e.g., Oncology for cancer, Cardiology for heart disease, Immunology for autoimmune conditions).
2. **Why do Oncology drugs often generate the highest revenue despite lower unit volumes?**  
   Specialty and oncology therapies have much higher unit prices (e.g., \$1,250/unit in PharmaLens) compared to mass-market chronic care drugs like Diabetes (\$185/unit).
3. **What is the difference between Volume (Units) and Value (Revenue)?**  
   Volume measures physical units/prescriptions dispensed; Value measures dollar sales. A drug can lead in volume (`GlucoBalance`) while another leads in value (`OncoVex`).
4. **Why do pharma companies track regional sales performance?**  
   Regions differ in healthcare infrastructure, payer coverage, disease prevalence, and sales force effectiveness. Regional tracking guides resource allocation.
5. **What is seasonality in pharmaceutical sales?**  
   Recurring monthly patterns—for example, Q4 spikes due to year-end inventory stocking or patients meeting insurance deductibles, and Q1 dips when deductibles reset.

---

## Part 7: 5 Business Interpretation Questions

1. **If `OncoVex` generates 45% of total revenue, is that good or risky?**  
   It shows strong product-market fit, but high revenue concentration is a risk—if a competitor launches or a patent expires, nearly half of revenue is exposed.
2. **If a region has high transaction count but low revenue, what does that mean?**  
   Customers in that region are buying lower-priced products (like Diabetes/Respiratory) or smaller order sizes.
3. **If Month-over-Month revenue drops 10% in January, should management panic?**  
   Not necessarily. Comparing January to December often shows a post-Q4 seasonal dip. It's better to check Year-over-Year (YoY) trends too.
4. **How would you prioritize which region to invest more sales reps in?**  
   Look at revenue per rep, regional market potential, and growth rate—not just current total revenue.
5. **What would you tell a client who asks "Which product should we focus on?"**  
   Separate the answer by goal: focus on **OncoVex** for high-margin revenue growth, and **GlucoBalance/CardioPulse** for high-volume market reach.
