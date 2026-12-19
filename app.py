from pathlib import Path
import pandas as pd
import streamlit as st

st.set_page_config(page_title="E-commerce Profitability Dashboard", layout="wide")
st.title("E-commerce Sales & Profitability Dashboard")

csv_path = Path("Data/superstore_cleaned.csv")
df = pd.read_csv(csv_path)

# Filters
regions = ["All"] + sorted(df["Region"].dropna().unique().tolist())
selected_region = st.sidebar.selectbox("Region", regions)

categories = ["All"] + sorted(df["Category"].dropna().unique().tolist())
selected_category = st.sidebar.selectbox("Category", categories)

filtered = df.copy()
if selected_region != "All":
    filtered = filtered[filtered["Region"] == selected_region]
if selected_category != "All":
    filtered = filtered[filtered["Category"] == selected_category]

# KPIs
total_sales = filtered["Sales"].sum()
total_profit = filtered["Profit"].sum()
margin = (total_profit / total_sales * 100) if total_sales else 0
loss_rate = (filtered["Profit"] < 0).mean() * 100 if len(filtered) else 0

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Sales", f"${total_sales:,.2f}")
c2.metric("Total Profit", f"${total_profit:,.2f}")
c3.metric("Profit Margin", f"{margin:.2f}%")
c4.metric("Loss Order Rate", f"{loss_rate:.2f}%")

# Charts
col_left, col_right = st.columns(2)
with col_left:
    st.subheader("Profit by Sub-Category")
    sub_profit = filtered.groupby("Sub-Category")["Profit"].sum().sort_values()
    st.bar_chart(sub_profit)

with col_right:
    st.subheader("Profit by Ship Mode")
    ship_profit = filtered.groupby("Ship Mode")["Profit"].sum().sort_values(ascending=False)
    st.bar_chart(ship_profit)

st.subheader("Discount vs Average Profit")
disc_profit = filtered.groupby("Discount")["Profit"].mean()
st.line_chart(disc_profit)