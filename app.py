import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Business KPI Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Business KPI Dashboard")
st.write("Global Superstore Sales Analysis")

# Load dataset
df = pd.read_csv("clean_dataset.csv", encoding="latin1")

df["Order Date"] = pd.to_datetime(df["Order Date"])

# Sidebar filters
st.sidebar.header("Dashboard Filters")
start_date = st.sidebar.date_input(
    "Start Date",
    df["Order Date"].min().date()
)

end_date = st.sidebar.date_input(
    "End Date",
    df["Order Date"].max().date()
)
cities = ["All"] + sorted(df["City"].dropna().unique().tolist())
selected_city = st.sidebar.selectbox("Select City", cities)

categories = ["All"] + sorted(df["Category"].dropna().unique().tolist())
selected_category = st.sidebar.selectbox("Select Category", categories)

filtered_df = df.copy()
filtered_df = filtered_df[
    (filtered_df["Order Date"].dt.date >= start_date) &
    (filtered_df["Order Date"].dt.date <= end_date)
]
if selected_city != "All":
    filtered_df = filtered_df[filtered_df["City"] == selected_city]

if selected_category != "All":
    filtered_df = filtered_df[filtered_df["Category"] == selected_category]

# KPI calculations
total_revenue = filtered_df["Sales"].sum()
total_profit = filtered_df["Profit"].sum()
total_orders = filtered_df["Order ID"].nunique()
avg_order_value = total_revenue / total_orders if total_orders else 0

# KPI cards
col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Revenue", f"${total_revenue:,.2f}")
col2.metric("Total Profit", f"${total_profit:,.2f}")
col3.metric("Total Orders", f"{total_orders:,}")
col4.metric("Average Order Value", f"${avg_order_value:,.2f}")

col5, col6 = st.columns(2)

col5.metric("Customer Acquisition Cost", "N/A")
col6.metric("Churn Rate", "N/A")

st.divider()

# Monthly sales trend
st.subheader("Monthly Revenue Trend")

monthly_sales = (
    filtered_df.groupby(filtered_df["Order Date"].dt.to_period("M"))["Sales"]
    .sum()
    .reset_index()
)

monthly_sales["Month"] = monthly_sales["Order Date"].astype(str)

fig = px.area(
    monthly_sales,
    x="Month",
    y="Sales",
    title="Monthly Revenue"
)

st.plotly_chart(fig, use_container_width=True)

# Category analysis
st.subheader("Sales by Category")

category_sales = (
    filtered_df.groupby("Category")["Sales"]
    .sum()
    .reset_index()
)

fig2 = px.bar(
    category_sales,
    x="Category",
    y="Sales",
    color="Category",
    title="Category-wise Sales"
)

st.plotly_chart(fig2, use_container_width=True)

# Geographic analysis
st.subheader("Sales by City")

city_sales = (
    filtered_df.groupby("City")["Sales"]
    .sum()
    .reset_index()
)

fig3 = px.bar(
    city_sales,
    x="City",
    y="Sales",
    title="City-wise Revenue"
)

st.plotly_chart(fig3, use_container_width=True)
# Geographic Sales Map
st.subheader("Geographic Sales Map")

country_sales = (
    filtered_df.groupby("Country")["Sales"]
    .sum()
    .reset_index()
)

fig4 = px.choropleth(
    country_sales,
    locations="Country",
    locationmode="country names",
    color="Sales",
    hover_name="Country",
    title="Country-wise Revenue Map",
    color_continuous_scale="Viridis"
)

st.plotly_chart(fig4, use_container_width=True)
# Additional KPI information
st.subheader("Additional Business Metrics")

st.write("Customer Acquisition Cost: Not available in the dataset.")
st.write("Churn Rate: Not available in the dataset because customer retention data is missing.")

st.success("Dashboard loaded successfully!")
# PDF Export
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from io import BytesIO

pdf_buffer = BytesIO()
pdf = canvas.Canvas(pdf_buffer, pagesize=letter)

pdf.drawString(50, 750, "Business KPI Dashboard")
pdf.drawString(50, 710, f"Total Revenue: ${total_revenue:,.2f}")
pdf.drawString(50, 680, f"Total Profit: ${total_profit:,.2f}")
pdf.drawString(50, 650, f"Total Orders: {total_orders}")
pdf.drawString(50, 620, f"Average Order Value: ${avg_order_value:,.2f}")
pdf.drawString(50, 590, "Customer Acquisition Cost: Not Available")
pdf.drawString(50, 560, "Churn Rate: Not Available")

pdf.save()
pdf_buffer.seek(0)

st.download_button(
    "Download Dashboard PDF",
    data=pdf_buffer,
    file_name="Business_KPI_Dashboard.pdf",
    mime="application/pdf"
)
st.download_button(
    "Download Filtered Data",
    filtered_df.to_csv(index=False),
    "dashboard_data.csv",
    "text/csv"
)