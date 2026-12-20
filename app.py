
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


# =========================
# PAGE CONFIGURATION
# =========================

st.set_page_config(
    page_title="E-commerce Sales & Profitability",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================
# CUSTOM DESIGN
# =========================

st.markdown("""
<style>
    .stApp {
        background-color: #f5f8fa;
    }

    .main-title {
        font-size: 32px;
        font-weight: 750;
        color: #164e63;
        margin-bottom: 5px;
    }

    .subtitle {
        color: #64748b;
        font-size: 15px;
        margin-bottom: 25px;
    }

    .kpi-card {
        background: white;
        padding: 20px;
        border-radius: 12px;
        border-left: 5px solid #0d9488;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    }

    .kpi-label {
        color: #64748b;
        font-size: 14px;
    }

    .kpi-value {
        color: #164e63;
        font-size: 25px;
        font-weight: 750;
        margin-top: 8px;
    }

    h2, h3 {
        color: #164e63 !important;
    }

    [data-testid="stSidebar"] {
        background-color: #e8f3f2;
    }
</style>
""", unsafe_allow_html=True)


# =========================
# LOAD DATA
# =========================

@st.cache_data
def load_data():

    candidates = [
        Path("Data/superstore_cleaned.csv"),
        Path("Data/Data/SampleSuperstore.csv"),
        Path("SampleSuperstore.csv")
    ]

    csv_path = next(
        (p for p in candidates if p.exists()),
        None
    )

    if csv_path is None:
        raise FileNotFoundError(
            "Dataset not found. Check the Data folder."
        )

    encoding = (
        "utf-8"
        if csv_path.name == "superstore_cleaned.csv"
        else "windows-1252"
    )

    data = pd.read_csv(csv_path, encoding=encoding)

    data.columns = [
        str(col).strip() for col in data.columns
    ]

    required = [
        "Sales", "Profit", "Discount",
        "Region", "Category",
        "Sub-Category", "Segment", "Ship Mode"
    ]

    missing = [
        col for col in required
        if col not in data.columns
    ]

    if missing:
        raise ValueError(
            f"Missing required columns: {missing}"
        )

    for col in ["Sales", "Profit", "Discount"]:
        data[col] = pd.to_numeric(
            data[col], errors="coerce"
        )

    data = data.dropna(
        subset=["Sales", "Profit", "Discount"]
    ).copy()

    data["Profit Margin (%)"] = (
        data["Profit"]
        / data["Sales"].replace(0, float("nan"))
        * 100
    )

    data["Discount Slab"] = pd.cut(
        data["Discount"],
        bins=[-0.001, 0, 0.15, 0.3999, 1.0],
        labels=[
            "No Discount",
            "Low (1-15%)",
            "Medium (16-39%)",
            "Heavy (40%+)"
        ]
    )

    return data, csv_path


try:
    df, csv_path = load_data()

except Exception as error:
    st.error(f"Data loading error: {error}")
    st.stop()


# =========================
# HEADER
# =========================

st.markdown(
    '<div class="main-title">E-commerce Sales & Profitability Dashboard</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Business Performance | Sales Analysis | Profitability Insights</div>',
    unsafe_allow_html=True
)

st.caption(
    f"Dataset: {csv_path} | Records: {len(df):,}"
)


# =========================
# SIDEBAR FILTERS
# =========================

st.sidebar.title("Dashboard Filters")
st.sidebar.caption("Customize your analysis")

region_options = ["All"] + sorted(
    df["Region"].dropna().unique().tolist()
)

category_options = ["All"] + sorted(
    df["Category"].dropna().unique().tolist()
)

segment_options = ["All"] + sorted(
    df["Segment"].dropna().unique().tolist()
)

ship_options = ["All"] + sorted(
    df["Ship Mode"].dropna().unique().tolist()
)

selected_region = st.sidebar.selectbox(
    "Select Region", region_options
)

selected_category = st.sidebar.selectbox(
    "Select Category", category_options
)

selected_segment = st.sidebar.selectbox(
    "Select Segment", segment_options
)

selected_ship = st.sidebar.selectbox(
    "Select Ship Mode", ship_options
)

filtered = df.copy()

if selected_region != "All":
    filtered = filtered[
        filtered["Region"] == selected_region
    ]

if selected_category != "All":
    filtered = filtered[
        filtered["Category"] == selected_category
    ]

if selected_segment != "All":
    filtered = filtered[
        filtered["Segment"] == selected_segment
    ]

if selected_ship != "All":
    filtered = filtered[
        filtered["Ship Mode"] == selected_ship
    ]


# =========================
# KPI CALCULATIONS
# =========================

total_sales = filtered["Sales"].sum()
total_profit = filtered["Profit"].sum()

profit_margin = (
    total_profit / total_sales * 100
    if total_sales != 0 else 0
)

loss_rate = (
    (filtered["Profit"] < 0).mean() * 100
    if len(filtered) else 0
)

total_rows = len(filtered)


# =========================
# KPI CARDS
# =========================

st.subheader("Business Performance Overview")

k1, k2, k3, k4 = st.columns(4)

kpis = [
    (k1, "Total Sales", f"${total_sales:,.2f}"),
    (k2, "Total Profit", f"${total_profit:,.2f}"),
    (k3, "Profit Margin", f"{profit_margin:.2f}%"),
    (k4, "Loss-Making Row Rate", f"{loss_rate:.2f}%")
]

for col, label, value in kpis:

    with col:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">{label}</div>
                <div class="kpi-value">{value}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

st.caption(
    f"Filtered records: {total_rows:,}"
)

if total_rows == 0:
    st.warning("No records match the selected filters.")
    st.stop()


# =========================
# CHART THEME
# =========================

chart_template = "plotly_white"


# =========================
# SALES ANALYSIS
# =========================

st.divider()
st.header("Sales Performance Analysis")

left, right = st.columns(2)

with left:

    st.subheader("Sales by Category")

    category_sales = (
        filtered.groupby("Category")["Sales"]
        .sum()
        .reset_index()
        .sort_values("Sales", ascending=False)
    )

    fig = px.bar(
        category_sales,
        x="Category",
        y="Sales",
        color="Category",
        text_auto=".2s",
        title="Total Sales by Category",
        template=chart_template
    )

    fig.update_layout(showlegend=False)

    st.plotly_chart(fig, use_container_width=True)


with right:

    st.subheader("Sales by Region")

    region_sales = (
        filtered.groupby("Region")["Sales"]
        .sum()
        .reset_index()
        .sort_values("Sales", ascending=False)
    )

    fig = px.bar(
        region_sales,
        x="Region",
        y="Sales",
        color="Region",
        text_auto=".2s",
        title="Regional Sales Performance",
        template=chart_template
    )

    fig.update_layout(showlegend=False)

    st.plotly_chart(fig, use_container_width=True)


# =========================
# PROFIT ANALYSIS
# =========================

st.divider()
st.header("Profitability Analysis")

left, right = st.columns(2)

with left:

    st.subheader("Profit by Sub-Category")

    subcat_profit = (
        filtered.groupby("Sub-Category")["Profit"]
        .sum()
        .reset_index()
        .sort_values("Profit")
    )

    fig = px.bar(
        subcat_profit,
        x="Profit",
        y="Sub-Category",
        orientation="h",
        color="Profit",
        color_continuous_scale="RdYlGn",
        title="Sub-Category Profitability",
        template=chart_template
    )

    st.plotly_chart(fig, use_container_width=True)


with right:

    st.subheader("Profit by Ship Mode")

    ship_profit = (
        filtered.groupby("Ship Mode")["Profit"]
        .sum()
        .reset_index()
        .sort_values("Profit", ascending=False)
    )

    fig = px.bar(
        ship_profit,
        x="Ship Mode",
        y="Profit",
        color="Profit",
        text_auto=".2s",
        title="Profit by Shipping Method",
        template=chart_template
    )

    st.plotly_chart(fig, use_container_width=True)


# =========================
# REGION AND CATEGORY HEATMAP
# =========================

st.subheader("Regional Profitability Heatmap")

pivot = filtered.pivot_table(
    index="Region",
    columns="Category",
    values="Profit",
    aggfunc="sum",
    observed=False
)

fig = px.imshow(
    pivot,
    text_auto=".2s",
    color_continuous_scale="RdYlGn",
    color_continuous_midpoint=0,
    aspect="auto",
    title="Profit: Region vs Category",
    template=chart_template
)

st.plotly_chart(fig, use_container_width=True)


# =========================
# DISCOUNT ANALYSIS
# =========================

st.divider()
st.header("Discount Impact Analysis")

left, right = st.columns(2)

with left:

    st.subheader("Discount vs Average Profit")

    discount_profit = (
        filtered.groupby("Discount")["Profit"]
        .mean()
        .reset_index()
        .sort_values("Discount")
    )

    fig = px.line(
        discount_profit,
        x="Discount",
        y="Profit",
        markers=True,
        title="Average Profit at Different Discount Levels",
        template=chart_template
    )

    st.plotly_chart(fig, use_container_width=True)


with right:

    st.subheader("Loss-Making Rate by Discount Slab")

    slab_data = (
        filtered.groupby("Discount Slab", observed=False)
        .agg(
            loss_rate=(
                "Profit",
                lambda x: (x < 0).mean() * 100
            )
        )
        .reset_index()
    )

    fig = px.bar(
        slab_data,
        x="Discount Slab",
        y="loss_rate",
        color="loss_rate",
        text_auto=".2f",
        title="Loss-Making Row Rate by Discount",
        template=chart_template
    )

    st.plotly_chart(fig, use_container_width=True)


# =========================
# BUSINESS INSIGHTS
# =========================

st.divider()
st.header("Business Insights & Recommendations")

best_category = (
    filtered.groupby("Category")["Profit"]
    .sum()
    .idxmax()
)

worst_subcategory = (
    filtered.groupby("Sub-Category")["Profit"]
    .sum()
    .idxmin()
)

highest_discount_slab = (
    filtered.groupby("Discount Slab", observed=False)["Profit"]
    .mean()
    .idxmin()
)

st.markdown(
    f"""
    **1. Most Profitable Category**

    {best_category} generates the highest total profit
    among the selected records.

    **2. Lowest Performing Sub-Category**

    {worst_subcategory} has the lowest total profit.
    Review its pricing, discount and cost structure.

    **3. Discount Performance**

    {highest_discount_slab} has the lowest average profit.
    Evaluate discount policies before increasing promotions.

    **4. Overall Profitability**

    The current filtered profit margin is {profit_margin:.2f}%.
    The loss-making row rate is {loss_rate:.2f}%.
    """
)


# =========================
# DATA TABLE
# =========================

with st.expander("View Filtered Dataset"):

    st.dataframe(
        filtered,
        use_container_width=True,
        hide_index=True
    )


# =========================
# DOWNLOAD REPORT
# =========================

st.divider()

st.subheader("Download Analysis Data")

csv_data = filtered.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Filtered Dataset (CSV)",
    data=csv_data,
    file_name="superstore_filtered_analysis.csv",
    mime="text/csv"
)


# =========================
# FOOTER
# =========================

st.divider()

st.caption(
    "E-commerce Sales & Profitability Analysis | "
    "Python • SQL • Streamlit • Plotly"
)
