from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def resolve_input_csv() -> Path:
    candidates = [
        Path("Data/superstore_cleaned.csv"),
        Path("Data/Data/SampleSuperstore.csv"),
        Path("SampleSuperstore.csv"),
    ]
    for path in candidates:
        if path.exists():
            return path
    matches = list(Path(".").rglob("*Superstore*.csv"))
    if matches:
        return matches[0]
    raise FileNotFoundError("Could not locate any Superstore CSV file in the repository.")


def main() -> None:
    csv_path = resolve_input_csv()
    encoding = "utf-8" if csv_path.name == "superstore_cleaned.csv" else "windows-1252"
    df = pd.read_csv(csv_path, encoding=encoding)
    df.columns = [str(col).strip() for col in df.columns]

    col_map = {col.lower().replace("_", " ").replace("-", " "): col for col in df.columns}
    order_col = col_map.get("order date")
    sales_col = col_map["sales"]
    profit_col = col_map["profit"]
    discount_col = col_map["discount"]
    ship_mode_col = col_map["ship mode"]
    segment_col = col_map["segment"]
    region_col = col_map["region"]
    category_col = col_map["category"]
    subcat_col = col_map["sub category"]

    df[sales_col] = pd.to_numeric(df[sales_col], errors="coerce")
    df[profit_col] = pd.to_numeric(df[profit_col], errors="coerce")
    df[discount_col] = pd.to_numeric(df[discount_col], errors="coerce")

    df["Profit Margin (%)"] = (df[profit_col] / df[sales_col].replace(0, pd.NA)) * 100
    bins = [-0.01, 0.0, 0.15, 0.39, 1.0]
    labels = ["0% (No Discount)", "1-15% (Low)", "20-39% (Medium)", "40%+ (Heavy)"]
    df["Discount Slab"] = pd.cut(df[discount_col], bins=bins, labels=labels)

    if order_col:
        parsed_dates = pd.to_datetime(df[order_col], errors="coerce")
        if parsed_dates.notna().any():
            df["YearMonth"] = parsed_dates.dt.to_period("M").astype(str)
            monthly = (
                df.dropna(subset=["YearMonth"])
                .groupby("YearMonth", as_index=False)
                .agg(sales=(sales_col, "sum"), profit=(profit_col, "sum"))
            )
            monthly["Profit_MoM_Pct"] = monthly["profit"].pct_change() * 100
            monthly.to_csv(Path("Data/monthly_summary.csv"), index=False)
        else:
            print("Note: 'Order Date' exists but has no valid dates; monthly trend skipped.")
    else:
        print("Note: 'Order Date' column not found in dataset; monthly trend skipped.")

    data_dir = Path("Data")
    visuals_dir = Path("visuals")
    data_dir.mkdir(exist_ok=True)
    visuals_dir.mkdir(exist_ok=True)

    df.to_csv(data_dir / "superstore_cleaned.csv", index=False)

    slab_summary = (
        df.groupby("Discount Slab", observed=False)
        .agg(
            orders=(profit_col, "count"),
            sales=(sales_col, "sum"),
            profit=(profit_col, "sum"),
            loss_rate_pct=(profit_col, lambda s: (s < 0).mean() * 100),
        )
        .round(2)
    )
    print("\n=== Discount Slab Summary ===")
    print(slab_summary)

    ship_summary = (
        df.groupby(ship_mode_col, observed=False)
        .agg(
            total_profit=(profit_col, "sum"),
            avg_margin=("Profit Margin (%)", "mean"),
        )
        .round(2)
    )
    print("\n=== Shipping Mode Summary ===")
    print(ship_summary)

    segment_slab_summary = (
        df.groupby([segment_col, "Discount Slab"], observed=False)
        .agg(
            orders=(profit_col, "count"),
            sales=(sales_col, "sum"),
            profit=(profit_col, "sum"),
            loss_rate_pct=(profit_col, lambda s: (s < 0).mean() * 100),
        )
        .reset_index()
    )
    segment_slab_summary.to_csv(data_dir / "segment_discount_summary.csv", index=False)

    sns.set_theme(style="whitegrid")

    plt.figure(figsize=(10, 5))
    subcat_profit = df.groupby(subcat_col)[profit_col].sum().sort_values()
    sns.barplot(x=subcat_profit.values, y=subcat_profit.index)
    plt.title("Profit by Sub-Category")
    plt.xlabel("Total Profit ($)")
    plt.tight_layout()
    plt.savefig(visuals_dir / "profit_by_subcategory.png", dpi=200)
    plt.close()

    plt.figure(figsize=(8, 4.5))
    ship_profit = df.groupby(ship_mode_col)[profit_col].sum().sort_values(ascending=False)
    sns.barplot(x=ship_profit.index, y=ship_profit.values)
    plt.title("Profit by Ship Mode")
    plt.ylabel("Total Profit ($)")
    plt.tight_layout()
    plt.savefig(visuals_dir / "profit_by_ship_mode.png", dpi=200)
    plt.close()

    plt.figure(figsize=(8, 4.5))
    loss_rates = df.groupby("Discount Slab", observed=False)[profit_col].apply(lambda s: (s < 0).mean() * 100)
    sns.barplot(x=loss_rates.index.astype(str), y=loss_rates.values)
    plt.title("Loss Rate (%) by Discount Slab")
    plt.ylabel("Loss Rate (%)")
    plt.tight_layout()
    plt.savefig(visuals_dir / "discount_slab_loss_rate.png", dpi=200)
    plt.close()

    plt.figure(figsize=(8, 4.5))
    disc_profit = df.groupby(discount_col)[profit_col].mean()
    sns.lineplot(x=disc_profit.index, y=disc_profit.values, marker="o")
    plt.title("Discount vs Average Profit")
    plt.xlabel("Discount")
    plt.ylabel("Average Profit ($)")
    plt.tight_layout()
    plt.savefig(visuals_dir / "discount_vs_profit.png", dpi=200)
    plt.close()

    plt.figure(figsize=(8, 4.5))
    pivot = df.pivot_table(index=region_col, columns=category_col, values=profit_col, aggfunc="sum")
    sns.heatmap(pivot, annot=True, fmt=".0f", cmap="RdYlGn", center=0)
    plt.title("Profit Heatmap: Region vs Category")
    plt.tight_layout()
    plt.savefig(visuals_dir / "region_category_heatmap.png", dpi=200)
    plt.close()

    print(f"\nLoaded: {csv_path} | Rows: {len(df)} | Done!")


if __name__ == "__main__":
    main()