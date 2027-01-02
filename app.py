
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import date

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Restaurant 3D Analytics",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# 2. CUSTOM DARK THEME
# ==========================================

st.markdown("""
<style>
.stApp {
    background: #080d1a;
    color: #ffffff;
}

[data-testid="stMetric"] {
    background: linear-gradient(135deg,#162238,#101a2d);
    border: 1px solid #243b59;
    padding: 20px;
    border-radius: 15px;
}

[data-testid="stMetricLabel"] {
    color: #a8b8ce;
}

[data-testid="stMetricValue"] {
    color: #ffffff;
}

h1 {
    color: #ffffff;
    font-weight: 800;
}

h2, h3 {
    color: #e2e8f0;
}

[data-testid="stSidebar"] {
    background: #101a2d;
}

div[data-testid="stPlotlyChart"] {
    background: #101a2d;
    border-radius: 15px;
    padding: 8px;
}

</style>
""", unsafe_allow_html=True)

# ==========================================
# 3. GENERATE DATASET
# ==========================================

@st.cache_data
def generate_data():

    np.random.seed(42)

    names = [
        "Aarav", "Rahul", "Priya", "Anjali",
        "Rohit", "Neha", "Amit", "Sneha",
        "Vikash", "Pooja", "Karan", "Riya",
        "Arjun", "Simran", "Mohit", "Kavita",
        "Varun", "Nisha", "Sahil", "Meera"
    ]

    departments = [
        "Kitchen", "Service", "Management", "Billing"
    ]

    employees = pd.DataFrame({
        "Employee_ID": range(101, 121),
        "Employee_Name": names,
        "Department": np.random.choice(
            departments, 20
        ),
        "Salary": np.random.randint(
            15000, 45000, 20
        ),
        "Experience": np.random.randint(
            1, 12, 20
        ),
        "Rating": np.round(
            np.random.uniform(3, 5, 20), 1
        )
    })

    dates = pd.date_range(
        "2026-01-01",
        "2026-12-30",
        freq="D"
    )

    count = 2000

    sales = pd.DataFrame({
        "Order_ID": range(1001, 1001 + count),
        "Date": np.random.choice(dates, count),
        "Employee_ID": np.random.choice(
            employees["Employee_ID"], count
        ),
        "Orders": np.random.randint(1, 6, count),
        "Sales": np.random.randint(500, 8000, count),
        "Cost": np.random.randint(200, 4500, count)
    })

    sales["Profit"] = (
        sales["Sales"] - sales["Cost"]
    )

    sales["Month"] = sales["Date"].dt.strftime("%b")
    sales["Month_Number"] = sales["Date"].dt.month

    sales = sales.merge(
        employees,
        on="Employee_ID",
        how="left"
    )

    return employees, sales


employees, sales = generate_data()

# ==========================================
# 4. SIDEBAR FILTERS
# ==========================================

st.sidebar.title("🍽️ Restaurant Analytics")
st.sidebar.caption("Business Intelligence System")

st.sidebar.divider()

st.sidebar.subheader("Dashboard Filters")

departments = st.sidebar.multiselect(
    "Department",
    options=sorted(employees["Department"].unique()),
    default=sorted(employees["Department"].unique())
)

employee_list = employees[
    employees["Department"].isin(departments)
]["Employee_Name"].tolist()

selected_employee = st.sidebar.selectbox(
    "Employee",
    ["All Employees"] + employee_list
)

start_date = st.sidebar.date_input(
    "Start Date",
    value=date(2026, 1, 1),
    min_value=date(2026, 1, 1),
    max_value=date(2026, 12, 30)
)

end_date = st.sidebar.date_input(
    "End Date",
    value=date(2026, 12, 30),
    min_value=date(2026, 1, 1),
    max_value=date(2026, 12, 30)
)

if start_date > end_date:
    st.error("Start date cannot be after end date.")
    st.stop()

# ==========================================
# 5. FILTER DATA
# ==========================================

filtered_sales = sales[
    (sales["Department"].isin(departments)) &
    (sales["Date"].dt.date >= start_date) &
    (sales["Date"].dt.date <= end_date)
].copy()

if selected_employee != "All Employees":
    filtered_sales = filtered_sales[
        filtered_sales["Employee_Name"] == selected_employee
    ]

# ==========================================
# 6. CALCULATE KPIs
# ==========================================

revenue = filtered_sales["Sales"].sum()
profit = filtered_sales["Profit"].sum()
orders = filtered_sales["Order_ID"].nunique()

avg_order = (
    revenue / orders if orders > 0 else 0
)

active_employees = filtered_sales[
    "Employee_ID"
].nunique()

profit_margin = (
    (profit / revenue) * 100 if revenue > 0 else 0
)

# ==========================================
# 7. DASHBOARD HEADER
# ==========================================

st.title("🍽️ Restaurant Management Dashboard")

st.markdown(
    "### Employee Performance & Sales Intelligence"
)

st.caption(
    "Interactive Business Analytics | 3D Visualization | 2026"
)

st.divider()

# ==========================================
# 8. KPI DASHBOARD
# ==========================================

st.subheader("📊 Business Overview")

c1, c2, c3 = st.columns(3)

c1.metric(
    "Total Revenue",
    f"₹{revenue:,.0f}"
)

c2.metric(
    "Total Profit",
    f"₹{profit:,.0f}"
)

c3.metric(
    "Total Orders",
    f"{orders:,}"
)

c4, c5, c6 = st.columns(3)

c4.metric(
    "Average Order Value",
    f"₹{avg_order:,.0f}"
)

c5.metric(
    "Active Employees",
    active_employees
)

c6.metric(
    "Profit Margin",
    f"{profit_margin:.1f}%"
)

st.divider()

# ==========================================
# 9. SALES ANALYTICS
# ==========================================

st.header("📈 Sales Analytics")

col1, col2 = st.columns(2)

with col1:

    daily = (
        filtered_sales.groupby("Date")["Sales"]
        .sum()
        .reset_index()
        .sort_values("Date")
    )

    fig = px.line(
        daily,
        x="Date",
        y="Sales",
        title="Daily Revenue Trend",
        markers=True,
        template="plotly_dark"
    )

    fig.update_traces(
        line=dict(width=3, color="#00d4ff")
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

with col2:

    department_sales = (
        filtered_sales.groupby("Department")["Sales"]
        .sum()
        .reset_index()
    )

    fig = px.pie(
        department_sales,
        names="Department",
        values="Sales",
        hole=0.55,
        title="Department Revenue Distribution",
        template="plotly_dark"
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

# ==========================================
# 10. MONTHLY REVENUE
# ==========================================

st.header("📅 Monthly Revenue Analysis")

monthly = (
    filtered_sales.groupby("Month_Number")["Sales"]
    .sum()
    .reset_index()
    .sort_values("Month_Number")
)

monthly["Month"] = pd.to_datetime(
    monthly["Month_Number"],
    format="%m"
).dt.strftime("%B")

fig = px.bar(
    monthly,
    x="Month",
    y="Sales",
    text_auto=".2s",
    title="Monthly Restaurant Revenue",
    template="plotly_dark"
)

st.plotly_chart(
    fig,
    width="stretch"
)

# ==========================================
# 11. EMPLOYEE PERFORMANCE
# ==========================================

st.divider()

st.header("👨‍💼 Employee Performance Analytics")

performance = (
    filtered_sales.groupby(
        ["Employee_ID", "Employee_Name", "Department"]
    )
    .agg(
        Total_Sales=("Sales", "sum"),
        Total_Profit=("Profit", "sum"),
        Total_Orders=("Order_ID", "nunique")
    )
    .reset_index()
)

performance = performance.merge(
    employees[
        ["Employee_ID", "Salary", "Experience", "Rating"]
    ],
    on="Employee_ID",
    how="left"
)

if not performance.empty:

    fig = px.bar(
        performance.sort_values(
            "Total_Sales", ascending=False
        ),
        x="Employee_Name",
        y="Total_Sales",
        color="Department",
        title="Employee-wise Sales Performance",
        template="plotly_dark"
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

else:
    st.info("No employee records found.")

# ==========================================
# 12. INTERACTIVE 3D EMPLOYEE CHART
# ==========================================

st.divider()

st.header("🌐 3D Employee Performance")

if not performance.empty:

    fig3d = px.scatter_3d(
        performance,
        x="Total_Sales",
        y="Total_Orders",
        z="Total_Profit",
        color="Department",
        size="Rating",
        hover_name="Employee_Name",
        hover_data=[
            "Experience",
            "Rating",
            "Salary"
        ],
        title="3D Employee Performance Analysis",
        template="plotly_dark"
    )

    fig3d.update_layout(
        height=700,
        scene=dict(
            xaxis_title="Total Revenue",
            yaxis_title="Total Orders",
            zaxis_title="Total Profit",
            bgcolor="#080d1a"
        ),
        paper_bgcolor="#101a2d"
    )

    st.plotly_chart(
        fig3d,
        width="stretch"
    )

# ==========================================
# 13. 3D DEPARTMENT SALES
# ==========================================

st.header("🚀 3D Department Sales Analysis")

monthly_department = (
    filtered_sales.groupby(
        ["Month_Number", "Department"]
    )["Sales"]
    .sum()
    .reset_index()
)

if not monthly_department.empty:

    fig = px.scatter_3d(
        monthly_department,
        x="Month_Number",
        y="Department",
        z="Sales",
        color="Department",
        size="Sales",
        title="3D Monthly Department Revenue",
        template="plotly_dark"
    )

    fig.update_layout(
        height=650,
        scene=dict(
            xaxis_title="Month Number",
            yaxis_title="Department",
            zaxis_title="Revenue",
            bgcolor="#080d1a"
        )
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

# ==========================================
# 14. EMPLOYEE DATA TABLE
# ==========================================

st.divider()

st.header("📋 Employee Performance Report")

if not performance.empty:

    st.dataframe(
        performance.sort_values(
            "Total_Sales",
            ascending=False
        ),
        width="stretch",
        hide_index=True
    )

# ==========================================
# 15. EMPLOYEE RANKING
# ==========================================

st.header("🏆 Top 5 Employees")

if not performance.empty:

    top5 = performance.nlargest(
        5, "Total_Sales"
    )

    fig = px.bar(
        top5,
        x="Total_Sales",
        y="Employee_Name",
        orientation="h",
        color="Department",
        text_auto=".2s",
        title="Top 5 Employees by Revenue",
        template="plotly_dark"
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

# ==========================================
# 16. DATA EXPORT
# ==========================================

st.divider()

st.header("📥 Download Business Reports")

col1, col2 = st.columns(2)

with col1:

    st.download_button(
        "Download Sales CSV",
        data=filtered_sales.to_csv(
            index=False
        ).encode("utf-8"),
        file_name="restaurant_sales.csv",
        mime="text/csv"
    )

with col2:

    employee_data = performance.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "Download Employee CSV",
        data=employee_data,
        file_name="employee_performance.csv",
        mime="text/csv"
    )

# ==========================================
# 17. BUSINESS INSIGHTS
# ==========================================

st.divider()

st.header("💡 Business Insights")

if not performance.empty:

    best_employee = performance.loc[
        performance["Total_Sales"].idxmax()
    ]

    best_department = (
        filtered_sales.groupby("Department")["Sales"]
        .sum()
    )

    st.success(
        f"Top Employee: {best_employee['Employee_Name']} "
        f"with revenue of ₹{best_employee['Total_Sales']:,.0f}"
    )

    if not best_department.empty:

        st.info(
            f"Highest Revenue Department: "
            f"{best_department.idxmax()}"
        )

    st.write(
        f"Overall profit margin: {profit_margin:.2f}%"
    )

else:
    st.info("No business insights available for these filters.")

# ==========================================
# 18. FOOTER
# ==========================================

st.divider()

st.markdown(
    """
    <center>
    <p style='color:#8294ad;'>
    Restaurant Employee & Sales Management Dashboard
    <br>
    Built with Python | Pandas | NumPy | Plotly | Streamlit
    </p>
    </center>
    """,
    unsafe_allow_html=True
)

