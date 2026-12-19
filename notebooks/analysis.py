from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

csv_file = next(Path(".").rglob("SampleSuperstore.csv"))
df = pd.read_csv(csv_file, encoding="windows-1252")

df.columns = [str(c).strip() for c in df.columns]
print("Columns in CSV:", list(df.columns))

col_map = {c.lower().replace("_", " ").replace("-", " "): c for c in df.columns}

order_col = col_map.get("order date")
ship_col = col_map.get("ship date")
sales_col = col_map.get("sales")
profit_col = col_map.get("profit")
discount_col = col_map.get("discount")
subcat_col = col_map.get("sub category")
ship_mode_col = col_map.get("ship mode")
customer_col = col_map.get("customer name")

out_dir = Path("visuals")
out_dir.mkdir(exist_ok=True)

if sales_col and profit_col:
    df["Profit Margin (%)"] = (df[profit_col] / df[sales_col].replace(0, pd.NA)) * 100

# 1. Monthly Sales & Profit (only if Order Date exists)
if order_col and sales_col and profit_col:
    df[order_col] = pd.to_datetime(df[order_col], errors="coerce")
    df["YearMonth"] = df[order_col].dt.to_period("M").astype(str)
    monthly = df.groupby("YearMonth")[[sales_col, profit_col]].sum().reset_index()

    plt.figure(figsize=(12, 5))
    plt.plot(monthly["YearMonth"], monthly[sales_col], label="Sales ($)", linewidth=2)
    plt.plot(monthly["YearMonth"], monthly[profit_col], label="Profit ($)", linewidth=2)
    plt.xticks(rotation=60, ha="right", fontsize=8)
    plt.title("Monthly Sales vs Profit Trend", fontsize=13, fontweight="bold")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_dir / "monthly_sales_profit_trend.png", dpi=300)
    plt.close()

# 2. Discount Slab Leakage
if discount_col and profit_col:
    bins = [-0.01, 0.0, 0.15, 0.39, 1.0]
    labels = ["0% (No Discount)", "1-15% (Low)", "20-39% (Medium)", "40%+ (Heavy)"]
    df["Discount Slab"] = pd.cut(df[discount_col], bins=bins, labels=labels)

    slab_summary = df.groupby("Discount Slab", observed=False).agg(
        orders=(profit_col, "count"),
        loss_orders=(profit_col, lambda s: (s < 0).sum()),
        total_profit=(profit_col, "sum"),
    )
    slab_summary["loss_rate_pct"] = (slab_summary["loss_orders"] / slab_summary["orders"]) * 100
    print("\n=== Discount Slab Summary ===")
    print(slab_summary.round(2))

    plt.figure(figsize=(8, 5))
    sns.barplot(x=slab_summary.index.astype(str), y=slab_summary["loss_rate_pct"])
    plt.title("Loss-Making Order Rate (%) by Discount Slab", fontsize=13, fontweight="bold")
    plt.ylabel("Loss Order Rate (%)")
    plt.tight_layout()
    plt.savefig(out_dir / "discount_slab_loss_rate.png", dpi=300)
    plt.close()

# 3. Ship Mode Profit & Shipping Days
if ship_mode_col and profit_col:
    agg_dict = {"total_profit": (profit_col, "sum")}
    if order_col and ship_col:
        df[ship_col] = pd.to_datetime(df[ship_col], errors="coerce")
        df["Shipping Days"] = (df[ship_col] - df[order_col]).dt.days
        agg_dict["avg_days"] = ("Shipping Days", "mean")
    if "Profit Margin (%)" in df.columns:
        agg_dict["avg_margin"] = ("Profit Margin (%)", "mean")

    ship_summary = df.groupby(ship_mode_col).agg(**agg_dict)
    print("\n=== Shipping Mode Summary ===")
    print(ship_summary.round(2))

    plt.figure(figsize=(8, 5))
    sns.barplot(x=ship_summary.index, y=ship_summary["total_profit"])
    plt.title("Total Profit by Shipping Mode", fontsize=13, fontweight="bold")
    plt.axhline(0, color="black", linewidth=0.8)
    plt.tight_layout()
    plt.savefig(out_dir / "profit_by_ship_mode.png", dpi=300)
    plt.close()

# 4. Pareto (80/20) on Customers
if customer_col and profit_col:
    cust_profit = (
        df.groupby(customer_col)[profit_col]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )
    pos_sum = cust_profit[profit_col].clip(lower=0).sum()
    if pos_sum > 0:
        cust_profit["cum_share_pct"] = cust_profit[profit_col].clip(lower=0).cumsum() / pos_sum * 100
        cust_profit["cust_pct"] = (cust_profit.index + 1) / len(cust_profit) * 100

        plt.figure(figsize=(8, 5))
        plt.plot(cust_profit["cust_pct"], cust_profit["cum_share_pct"], linewidth=2)
        plt.axhline(80, color="red", linestyle="--", linewidth=1, label="80% Profit Line")
        plt.title("Customer Profit Pareto Curve (80/20 Check)", fontsize=13, fontweight="bold")
        plt.xlabel("Cumulative % of Customers")
        plt.ylabel("Cumulative % of Positive Profit")
        plt.legend()
        plt.tight_layout()
        plt.savefig(out_dir / "customer_pareto_curve.png", dpi=300)
        plt.close()

    print("\n=== Top 5 Customers by Profit ===")
    print(cust_profit.head(5).round(2))

df.to_csv(Path("Data") / "superstore_cleaned.csv", index=False)
print("\nDone!")