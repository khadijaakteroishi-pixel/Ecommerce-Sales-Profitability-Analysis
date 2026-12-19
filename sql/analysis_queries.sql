-- 0. Optional Lookup Table for JOIN-based Shipping Margin Audits (MySQL 8.0)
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

-- 1. Overall KPIs
SELECT
    COUNT(*) AS total_orders,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit,
    ROUND(SUM(Profit) / NULLIF(SUM(Sales), 0) * 100, 2) AS profit_margin_pct,
    ROUND(AVG(CASE WHEN Profit < 0 THEN 1.0 ELSE 0.0 END) * 100, 2) AS loss_order_rate_pct
FROM superstore;

-- 2. Sub-Category Ranking & Running Profit (CTE + RANK + Window Function)
WITH subcat_metrics AS (
    SELECT
        Category,
        `Sub-Category`,
        COUNT(*) AS orders_count,
        SUM(Sales) AS total_sales,
        SUM(Profit) AS total_profit
    FROM superstore
    GROUP BY Category, `Sub-Category`
)
SELECT
    Category,
    `Sub-Category`,
    orders_count,
    ROUND(total_sales, 2) AS total_sales,
    ROUND(total_profit, 2) AS total_profit,
    RANK() OVER (PARTITION BY Category ORDER BY total_profit DESC) AS rank_within_category,
    DENSE_RANK() OVER (ORDER BY total_profit DESC) AS overall_profit_rank,
    ROUND(SUM(total_profit) OVER (ORDER BY total_profit DESC), 2) AS cumulative_profit
FROM subcat_metrics
ORDER BY total_profit DESC;

-- 3. Discount Slab Leakage & Customer Segment Breakdown (CTE + Segmentation)
WITH slabbed_orders AS (
    SELECT
        Segment,
        Sales,
        Profit,
        CASE
            WHEN Discount = 0 THEN '0% (No Discount)'
            WHEN Discount <= 0.15 THEN '1-15% (Low)'
            WHEN Discount < 0.40 THEN '20-39% (Medium)'
            ELSE '40%+ (Heavy)'
        END AS discount_slab
    FROM superstore
)
SELECT
    Segment,
    discount_slab,
    COUNT(*) AS orders_count,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit,
    ROUND(AVG(CASE WHEN Profit < 0 THEN 1.0 ELSE 0.0 END) * 100, 2) AS loss_rate_pct
FROM slabbed_orders
GROUP BY Segment, discount_slab
ORDER BY Segment, loss_rate_pct DESC;

-- 4. Shipping Efficiency vs Target Margin (LEFT JOIN + CTE + Window Share)
WITH ship_perf AS (
    SELECT
        `Ship Mode` AS ship_mode,
        COUNT(*) AS orders_count,
        SUM(Sales) AS total_sales,
        SUM(Profit) AS total_profit,
        SUM(Profit) / NULLIF(SUM(Sales), 0) * 100 AS realized_margin_pct
    FROM superstore
    GROUP BY `Ship Mode`
)
SELECT
    s.ship_mode,
    s.orders_count,
    ROUND(s.total_sales, 2) AS total_sales,
    ROUND(s.total_profit, 2) AS total_profit,
    ROUND(s.realized_margin_pct, 2) AS realized_margin_pct,
    t.target_margin_pct,
    ROUND(s.realized_margin_pct - COALESCE(t.target_margin_pct, 0), 2) AS variance_vs_target_pct,
    RANK() OVER (ORDER BY s.realized_margin_pct DESC) AS margin_efficiency_rank
FROM ship_perf s
LEFT JOIN shipping_tier_targets t
    ON s.ship_mode = t.ship_mode
ORDER BY margin_efficiency_rank;

-- 5. Region x Segment Performance & Share of Profit (CTE + Window Function)
WITH region_segment_perf AS (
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
    RANK() OVER (PARTITION BY Region ORDER BY total_profit DESC) AS segment_rank_in_region
FROM region_segment_perf
ORDER BY Region, segment_rank_in_region;

-- 6. Optional Monthly Analysis (run only if an Order Date column exists)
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