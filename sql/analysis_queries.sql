-- Lookup table for JOIN-based shipping margin checks (MySQL 8.0)
CREATE TEMPORARY TABLE IF NOT EXISTS shipping_tier_targets (
    ship_mode VARCHAR(32) PRIMARY KEY,
    target_margin_pct DECIMAL(5, 2) NOT NULL
);

INSERT INTO shipping_tier_targets (ship_mode, target_margin_pct) VALUES
    ('Second Class', 15.00),
    ('Same Day', 13.50),
    ('First Class', 12.00),
    ('Standard Class', 11.50)
ON DUPLICATE KEY UPDATE target_margin_pct = VALUES(target_margin_pct);

-- Q1: Overall KPIs (row-level basis; Order ID not present in extract)
SELECT
    COUNT(*) AS total_rows,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit,
    ROUND(SUM(Profit) / NULLIF(SUM(Sales), 0) * 100, 2) AS profit_margin_pct,
    ROUND(AVG(CASE WHEN Profit < 0 THEN 1.0 ELSE 0.0 END) * 100, 2) AS row_loss_rate_pct
FROM superstore;

-- Q2: Sub-Category Ranking & Cumulative Profit (CTE + RANK + Window Function)
WITH subcat_perf AS (
    SELECT
        Category,
        `Sub-Category`,
        COUNT(*) AS row_count,
        SUM(Sales) AS total_sales,
        SUM(Profit) AS total_profit
    FROM superstore
    GROUP BY Category, `Sub-Category`
)
SELECT
    Category,
    `Sub-Category`,
    row_count,
    ROUND(total_sales, 2) AS total_sales,
    ROUND(total_profit, 2) AS total_profit,
    RANK() OVER (PARTITION BY Category ORDER BY total_profit DESC) AS rank_in_category,
    DENSE_RANK() OVER (ORDER BY total_profit DESC) AS overall_profit_rank,
    ROUND(SUM(total_profit) OVER (ORDER BY total_profit DESC), 2) AS running_profit
FROM subcat_perf
ORDER BY total_profit DESC;

-- Q3: Discount Slab Leakage (aligned with 0.1-15% and 16-39% slabs)
WITH slabbed AS (
    SELECT
        Sales,
        Profit,
        CASE
            WHEN Discount = 0 THEN '0% (No Discount)'
            WHEN Discount <= 0.15 THEN '0.1-15% (Low)'
            WHEN Discount < 0.40 THEN '16-39% (Medium)'
            ELSE '40%+ (Heavy)'
        END AS discount_slab
    FROM superstore
)
SELECT
    discount_slab,
    COUNT(*) AS row_count,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit,
    ROUND(AVG(CASE WHEN Profit < 0 THEN 1.0 ELSE 0.0 END) * 100, 2) AS row_loss_rate_pct
FROM slabbed
GROUP BY discount_slab
ORDER BY row_loss_rate_pct DESC;

-- Q4: Customer Segment & Discount Leakage Segmentation
WITH seg_slabbed AS (
    SELECT
        Segment,
        CASE
            WHEN Discount = 0 THEN '0% (No Discount)'
            WHEN Discount <= 0.15 THEN '0.1-15% (Low)'
            WHEN Discount < 0.40 THEN '16-39% (Medium)'
            ELSE '40%+ (Heavy)'
        END AS discount_slab,
        Sales,
        Profit
    FROM superstore
)
SELECT
    Segment,
    discount_slab,
    COUNT(*) AS row_count,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit,
    ROUND(AVG(CASE WHEN Profit < 0 THEN 1.0 ELSE 0.0 END) * 100, 2) AS row_loss_rate_pct
FROM seg_slabbed
GROUP BY Segment, discount_slab
ORDER BY Segment, row_loss_rate_pct DESC;

-- Q5: Shipping Mode vs Target Margin (LEFT JOIN + CTE + Window RANK)
WITH ship_perf AS (
    SELECT
        `Ship Mode` AS ship_mode,
        COUNT(*) AS row_count,
        SUM(Sales) AS total_sales,
        SUM(Profit) AS total_profit,
        SUM(Profit) / NULLIF(SUM(Sales), 0) * 100 AS realized_margin_pct
    FROM superstore
    GROUP BY `Ship Mode`
)
SELECT
    s.ship_mode,
    s.row_count,
    ROUND(s.total_sales, 2) AS total_sales,
    ROUND(s.total_profit, 2) AS total_profit,
    ROUND(s.realized_margin_pct, 2) AS realized_margin_pct,
    t.target_margin_pct,
    ROUND(s.realized_margin_pct - COALESCE(t.target_margin_pct, 0), 2) AS margin_diff_pct,
    RANK() OVER (ORDER BY s.realized_margin_pct DESC) AS margin_rank
FROM ship_perf s
LEFT JOIN shipping_tier_targets t
    ON s.ship_mode = t.ship_mode
ORDER BY margin_rank;

-- Q6: Region x Segment Profit Share (CTE + Window Function; optional Monthly CTE below)
WITH region_seg AS (
    SELECT
        Region,
        Segment,
        SUM(Sales) AS total_sales,
        SUM(Profit) AS total_profit
    FROM superstore
    GROUP BY Region, Segment
)
SELECT
    Region,
    Segment,
    ROUND(total_sales, 2) AS total_sales,
    ROUND(total_profit, 2) AS total_profit,
    ROUND(total_profit * 100.0 / NULLIF(SUM(total_profit) OVER (), 0), 2) AS profit_share_pct,
    RANK() OVER (PARTITION BY Region ORDER BY total_profit DESC) AS rank_in_region
FROM region_seg
ORDER BY Region, rank_in_region;

-- Optional Monthly Analysis (run only when an Order Date column is present)
-- WITH monthly_perf AS (
--     SELECT
--         DATE_FORMAT(STR_TO_DATE(`Order Date`, '%Y-%m-%d'), '%Y-%m') AS order_ym,
--         SUM(Sales) AS total_sales,
--         SUM(Profit) AS total_profit
--     FROM superstore
--     WHERE `Order Date` IS NOT NULL
--     GROUP BY order_ym
-- )
-- SELECT
--     order_ym,
--     ROUND(total_sales, 2) AS total_sales,
--     ROUND(total_profit, 2) AS total_profit,
--     ROUND(
--         (total_profit - LAG(total_profit) OVER (ORDER BY order_ym))
--         / NULLIF(ABS(LAG(total_profit) OVER (ORDER BY order_ym)), 0) * 100,
--         2
--     ) AS mom_profit_pct
-- FROM monthly_perf
-- ORDER BY order_ym;