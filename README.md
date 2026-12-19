# E-commerce Sales & Profitability Analysis

End-to-end row-level profitability, discount-leakage, and shipping-margin analysis on the Sample Superstore extract (9,994 rows, 13 columns).

## Data Limitations & Assumptions
- **Missing `Order ID` & `Order Date`:** Unique order-level metrics and monthly/time-series trends are omitted; all loss rates and KPIs are computed on a **row-level** basis.
- **Discount Slab Labels:** Standardized across CSV, Python, and SQL as `0% (No Discount)`, `1-15% (Low)`, `20-39% (Medium)`, and `40%+ (Heavy)`.
- **SQL Shipping Target Assumption:** `shipping_tier_targets` in `sql/analysis_queries.sql` uses manually defined benchmark targets—not values derived from the dataset.

## Key KPIs (Row-Level Basis)
- **Total Sales:** $2,297,200.86
- **Total Profit:** $286,397.02
- **Overall Profit Margin:** ~12.47%
- **Loss-Making Row Rate:** 18.72%

## Key Findings
- **Heavy Discounting:** `40%+ (Heavy)` discount rows (1,139 rows) have a **97.72%** loss-making row rate, versus **0.00%** for `0% (No Discount)` (4,798 rows).
- **Loss-Making Sub-Categories:** `Tables` (-$17,725.48), `Bookcases` (-$3,472.56), and `Supplies` (-$1,189.10).
- **Shipping Margin Clarity:** `Standard Class` generates $164,088.79 total profit (11.01% average row-level margin; weighted margin differs from row-level average), while `Second Class` achieves **15.02% average row-level margin** ($57,446.64 profit).

## Interactive Dashboard
```bash
streamlit run app.py