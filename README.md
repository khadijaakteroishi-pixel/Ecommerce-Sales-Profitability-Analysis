# E-commerce Sales & Profitability Analysis

End-to-end profitability, discount-leakage, and shipping-margin analysis on the Sample Superstore extract (9,994 rows, 13 columns). `Order Date` and `Order ID` are absent in this extract, so time-series/MoM trends are omitted and loss rates are calculated on a **row-level** basis rather than unique order IDs.

## Key KPIs (Row-Level Basis)
- **Total Sales:** $2,297,200.86
- **Total Profit:** $286,397.02
- **Overall Profit Margin:** ~12.47%
- **Overall Row-Level Loss Rate:** 18.72%

## Key Findings
- **Heavy Discounting Destroys Margins:** `40%+ (Heavy)` discount rows (1,139 rows) have a **97.72%** row-level loss rate, while `0% (No Discount)` rows (4,798 rows) have **0.00%**.
- **Loss-Making Sub-Categories:** `Tables` (-$17,725.48), `Bookcases` (-$3,472.56), and `Supplies` (-$1,189.10).
- **Shipping Efficiency:** `Standard Class` leads total profit ($164,088.79, 11.01% margin), while `Second Class` leads margin efficiency (15.02%, $57,446.64 profit).

## Visualizations
- `visuals/profit_by_subcategory.png` — Profit by Sub-Category
- `visuals/profit_by_ship_mode.png` — Profit by Ship Mode
- `visuals/discount_slab_loss_rate.png` — Row-Level Loss Rate (%) by Discount Slab
- `visuals/discount_vs_profit.png` — Discount vs Average Profit
- `visuals/region_category_heatmap.png` — Profit Heatmap: Region vs Category

## Interactive Dashboard
```bash
streamlit run app.py