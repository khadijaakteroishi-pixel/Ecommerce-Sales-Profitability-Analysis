# 🛒 E-commerce Sales & Profitability Analysis

An end-to-end data analytics project focused on analyzing sales performance, profitability, discount impact, and shipping efficiency using Python, SQL, and an interactive Streamlit dashboard.

**🚀 Live Dashboard:** [View Interactive Dashboard](https://oishi-ecommerce-dashboard.streamlit.app/)

**📂 GitHub Repository:** [Ecommerce Sales & Profitability Analysis](https://github.com/khadijaakteroishi-pixel/Ecommerce-Sales-Profitability-Analysis)

---

## 📌 Project Overview

This project analyzes 9,994 records from the Sample Superstore dataset to identify business performance trends, profitability patterns, discount-related losses, and shipping performance.

The project combines Python-based data analysis, SQL queries, data visualization, and an interactive Streamlit dashboard to generate meaningful business insights and support data-driven decision-making.

## 🎯 Project Objectives

- Analyze overall sales and profitability.
- Identify loss-making product sub-categories.
- Investigate the relationship between discounts and profit.
- Evaluate shipping mode profitability.
- Compare business performance across regions, categories, and customer segments.
- Present findings through an interactive dashboard.

## 📊 Key Performance Indicators (KPIs)

| Metric | Result |
|---|---:|
| Total Sales | $2,297,200.86 |
| Total Profit | $286,397.02 |
| Overall Profit Margin | 12.47% |
| Loss-Making Row Rate | 18.72% |
| Heavy Discount Loss Rate | 97.72% |

## 🔍 Key Business Insights

### 1. Discount Impact
Rows with 40%+ discounts have a 97.72% loss-making rate, indicating significant discount-related profitability risks.

### 2. Loss-Making Sub-Categories

- Tables: -$17,725.48
- Bookcases: -$3,472.56
- Supplies: -$1,189.10

### 3. Shipping Performance

Second Class achieved a 15.02% average row-level profit margin, while Standard Class generated the highest total profit of $164,088.79.

### 4. Business Implication

Careful discount management and product-level profitability monitoring can help businesses reduce losses and improve profit performance.

---

## 📈 Interactive Dashboard

Explore the live dashboard to interact with business performance metrics and visualizations.

**Dashboard Features:**

- Interactive KPI cards.
- Region, Category, and Segment filters.
- Profit by Sub-Category analysis.
- Profit by Shipping Mode.
- Discount vs. Average Profit analysis.
- Dynamic business performance exploration.

👉 **[Launch Live Dashboard](https://oishi-ecommerce-dashboard.streamlit.app/)**

---

## 📸 Dashboard Preview

![Dashboard Overview](visuals/dashboard-overview.png)

---

## 🛠️ Technologies Used

| Category | Tools |
|---|---|
| Programming | Python |
| Data Analysis | Pandas, NumPy |
| Visualization | Matplotlib, Seaborn, Plotly |
| Database | MySQL |
| Dashboard | Streamlit |
| Version Control | Git, GitHub |

---

## 📁 Project Structure

```text
Ecommerce-Sales-Profitability-Analysis/
│
├── Data/
│   └── superstore_cleaned.csv
│
├── notebooks/
│
├── sql/
│
├── visuals/
│   └── dashboard-overview.png
│
├── app.py
├── requirements.txt
└── README.md
```

---

## ⚙️ How to Run Locally

### Step 1: Clone the repository

```bash
git clone https://github.com/khadijaakteroishi-pixel/Ecommerce-Sales-Profitability-Analysis.git
```

### Step 2: Navigate to the project folder

```bash
cd Ecommerce-Sales-Profitability-Analysis
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Run the Streamlit dashboard

```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

---

## ⚠️ Data Limitations & Assumptions

- The dataset does not contain usable Order ID and Order Date fields; therefore, unique order-level metrics and monthly trends are omitted.
- KPIs and loss rates are calculated on a row-level basis.
- Shipping tier target values used in SQL are manually defined benchmark assumptions, not dataset-derived values.

---

## 👩‍💻 Author

**Khadija Akter Oishi**

CSE Student | Aspiring Data Scientist & AI Researcher

- GitHub: [khadijaakteroishi-pixel](https://github.com/khadijaakteroishi-pixel)

---

⭐ If you find this project interesting, feel free to explore the repository and the interactive dashboard.