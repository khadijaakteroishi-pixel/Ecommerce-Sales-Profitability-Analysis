# E-commerce Sales & Profitability Analysis

End-to-end profitability, discount-leakage, and shipping-margin analysis on the Sample Superstore dataset (9,994 records, 13 columns; note: this extract does not include `Order Date`, so time-series trends are omitted).

## Key KPIs
- **Total Sales:** $2,297,200.86
- **Total Profit:** $286,397.02
- **Overall Profit Margin:** ~12.47%

## Key Findings
- **Heavy Discounting Destroys Margins:** Orders with **40%+ discount** (1,139 rows) have a **97.72%** loss-making rate, while **0% discount** orders (4,798 rows) have **0.00%** loss rate.
- **Loss-Making Sub-Categories:** `Tables` (-$17,725.48), `Bookcases` (-$3,472.56), and `Supplies` (-$1,189.10).
- **Shipping Efficiency:** `Standard Class` generates the highest total profit ($164,088.79, 11.01% avg margin), whereas `Second Class` achieves the highest average margin (15.02%, $57,446.64 profit).

## Actionable Recommendations
1. Cap or audit promotions above 20%—especially 40%+ discounts—with approval guardrails on `Tables` and `Bookcases`.
2. Re-evaluate shipping surcharges and minimum order thresholds on discounted `Standard Class` shipments.
3. Test targeted retention/upsell campaigns around `Second Class` where margin efficiency is strongest.

## Visuals
![Profit by Sub-Category](visuals/profit_by_subcategory.png)
![Discount vs Profit](visuals/discount_vs_profit.png)
![Discount Slab Loss Rate](visuals/discount_slab_loss_rate.png)
![Profit by Ship Mode](visuals/profit_by_ship_mode.png)
![Region vs Category Heatmap](visuals/region_category_heatmap.png)

## Project Structure
- `Data/superstore_cleaned.csv` — Cleaned dataset with derived profit margin and discount slab columns
- `notebooks/analysis.py` — Data engineering, discount leakage, shipping mode, and Pareto analysis script
- `sql/analysis_queries.sql` — MySQL 8.0 analytical and window-function queries
- `visuals/` — Exported PNG charts

## Tech Stack
- Python (`pandas`, `matplotlib`, `seaborn`)
- MySQL 8.0