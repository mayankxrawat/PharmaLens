-- ============================================================================
-- PharmaLens - SQL Analytical Queries (SQLite)
-- ============================================================================
-- Table: pharma_sales
-- Columns:
--   Transaction_ID, Date, Product_Name, Therapeutic_Area,
--   Region, Sales_Representative, Units_Sold, Unit_Price, Revenue
--
-- Note: All data is 100% synthetic and generated for portfolio demonstration.
-- ============================================================================


-- 1. Total Revenue
-- Calculates the overall revenue generated across all cleaned transactions.
SELECT
    ROUND(SUM(Revenue), 2) AS total_revenue
FROM pharma_sales;


-- 2. Total Units Sold
-- Calculates the total number of pharmaceutical units sold across all transactions.
SELECT
    SUM(Units_Sold) AS total_units_sold
FROM pharma_sales;


-- 3. Revenue by Product
-- Summarizes total revenue, total units sold, and transaction count per product.
SELECT
    Product_Name,
    Therapeutic_Area,
    COUNT(*) AS transaction_count,
    SUM(Units_Sold) AS total_units_sold,
    ROUND(SUM(Revenue), 2) AS total_revenue
FROM pharma_sales
GROUP BY Product_Name, Therapeutic_Area
ORDER BY total_revenue DESC;


-- 4. Revenue by Therapeutic Area
-- Compares sales performance across the 5 therapeutic areas.
SELECT
    Therapeutic_Area,
    COUNT(*) AS transaction_count,
    SUM(Units_Sold) AS total_units_sold,
    ROUND(SUM(Revenue), 2) AS total_revenue,
    ROUND(SUM(Revenue) * 100.0 / (SELECT SUM(Revenue) FROM pharma_sales), 2) AS revenue_share_pct
FROM pharma_sales
GROUP BY Therapeutic_Area
ORDER BY total_revenue DESC;


-- 5. Monthly Revenue
-- Tracks revenue and units sold month by month (YYYY-MM) to identify seasonality.
SELECT
    SUBSTR(Date, 1, 7) AS month,
    COUNT(*) AS transaction_count,
    SUM(Units_Sold) AS total_units_sold,
    ROUND(SUM(Revenue), 2) AS monthly_revenue
FROM pharma_sales
GROUP BY SUBSTR(Date, 1, 7)
ORDER BY month ASC;


-- 6. Region-Wise Sales Performance
-- Evaluates each geographical region's revenue, units sold, and market share %.
SELECT
    Region,
    COUNT(*) AS transaction_count,
    SUM(Units_Sold) AS total_units_sold,
    ROUND(SUM(Revenue), 2) AS total_revenue,
    ROUND(AVG(Revenue), 2) AS avg_transaction_revenue,
    ROUND(SUM(Revenue) * 100.0 / (SELECT SUM(Revenue) FROM pharma_sales), 2) AS revenue_share_pct
FROM pharma_sales
GROUP BY Region
ORDER BY total_revenue DESC;


-- 7. Top 5 Performing Products
-- Lists the top 5 products ranked by total revenue.
SELECT
    Product_Name,
    Therapeutic_Area,
    ROUND(SUM(Revenue), 2) AS total_revenue,
    SUM(Units_Sold) AS total_units_sold
FROM pharma_sales
GROUP BY Product_Name, Therapeutic_Area
ORDER BY total_revenue DESC
LIMIT 5;


-- 8. Average Product Revenue
-- Computes the average revenue per transaction and average unit price for each product.
SELECT
    Product_Name,
    ROUND(AVG(Revenue), 2) AS avg_revenue_per_transaction,
    ROUND(AVG(Units_Sold), 2) AS avg_units_per_transaction,
    ROUND(AVG(Unit_Price), 2) AS unit_price
FROM pharma_sales
GROUP BY Product_Name
ORDER BY avg_revenue_per_transaction DESC;


-- 9. Monthly Revenue Growth
-- Uses a CTE and the LAG() window function to compute Month-over-Month (MoM) revenue growth %.
WITH monthly_totals AS (
    SELECT
        SUBSTR(Date, 1, 7) AS month,
        ROUND(SUM(Revenue), 2) AS monthly_revenue
    FROM pharma_sales
    GROUP BY SUBSTR(Date, 1, 7)
)
SELECT
    month,
    monthly_revenue,
    LAG(monthly_revenue) OVER (ORDER BY month) AS previous_month_revenue,
    ROUND(monthly_revenue - LAG(monthly_revenue) OVER (ORDER BY month), 2) AS revenue_change,
    ROUND(
        (monthly_revenue - LAG(monthly_revenue) OVER (ORDER BY month)) * 100.0
        / LAG(monthly_revenue) OVER (ORDER BY month),
        2
    ) AS mom_growth_pct
FROM monthly_totals
ORDER BY month ASC;


-- 10. Best-Performing Region
-- Identifies the single highest-revenue geographical region.
SELECT
    Region,
    ROUND(SUM(Revenue), 2) AS total_revenue,
    SUM(Units_Sold) AS total_units_sold,
    ROUND(SUM(Revenue) * 100.0 / (SELECT SUM(Revenue) FROM pharma_sales), 2) AS revenue_share_pct
FROM pharma_sales
GROUP BY Region
ORDER BY total_revenue DESC
LIMIT 1;
