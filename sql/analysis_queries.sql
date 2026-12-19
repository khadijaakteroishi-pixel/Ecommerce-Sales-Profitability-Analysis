-- 1. Overall KPIs
SELECT
    COUNT(*) AS total_rows,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit,
    ROUND((SUM(Profit) / SUM(Sales)) * 100, 2) AS profit_margin_pct
FROM superstore;

-- 2. Profit by Sub-Category (Lowest first)
SELECT
    `Sub-Category`,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit
FROM superstore
GROUP BY `Sub-Category`
ORDER BY total_profit ASC;

-- 3. Discount Impact on Profit
SELECT
    Discount,
    COUNT(*) AS orders_count,
    ROUND(AVG(Profit), 2) AS avg_profit,
    ROUND(SUM(Profit), 2) AS total_profit
FROM superstore
GROUP BY Discount
ORDER BY Discount;

-- 4. Region vs Category Profit
SELECT
    Region,
    Category,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit
FROM superstore
GROUP BY Region, Category
ORDER BY Region, total_profit ASC;