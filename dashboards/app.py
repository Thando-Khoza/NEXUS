
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy import create_engine

# PAGE CONFIG
st.set_page_config(
    page_title="NEXUS | Executive Dashboard",
    page_icon="◈",
    layout="wide"
)

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "warehouse" / "nexus.db"

# DATABASE
@st.cache_data
def load_data():
    engine = create_engine(f"sqlite:///{DB_PATH}")

    with engine.connect() as connection:
        customers = pd.read_sql("SELECT * FROM customers", connection)
        subscriptions = pd.read_sql("SELECT * FROM subscriptions", connection)
        payments = pd.read_sql("SELECT * FROM payments", connection)
        plans = pd.read_sql("SELECT * FROM plans", connection)

    engine.dispose()

    return customers, subscriptions, payments, plans


customers, subscriptions, payments, plans = load_data()

# PREPARE DATA
payments["payment_date"] = pd.to_datetime(
    payments["payment_date"], errors="coerce"
)

paid = payments[payments["payment_status"] == "Paid"].copy()

total_revenue = paid["amount"].sum()
total_customers = customers["customer_id"].nunique()
active_subscriptions = (
    subscriptions["status"].str.lower() == "active"
).sum()

payment_success = (
    len(paid) / len(payments) * 100 if len(payments) else 0
)

# REVENUE BY MONTH
monthly_revenue = (
    paid.dropna(subset=["payment_date"])
    .assign(month=lambda x: x["payment_date"].dt.to_period("M").astype(str))
    .groupby("month", as_index=False)["amount"]
    .sum()
)

# REVENUE BY PLAN
plan_revenue = (
    paid.merge(subscriptions, on="subscription_id")
    .merge(plans, on="plan_id")
    .groupby("plan_name", as_index=False)["amount"]
    .sum()
    .sort_values("amount", ascending=False)
)

# REVENUE BY COUNTRY
country_revenue = (
    paid.merge(subscriptions, on="subscription_id")
    .merge(customers, on="customer_id")
    .groupby("country", as_index=False)["amount"]
    .sum()
    .sort_values("amount", ascending=False)
)

# PAYMENT STATUS
payment_status = (
    payments["payment_status"]
    .value_counts()
    .rename_axis("status")
    .reset_index(name="count")
)

# CUSTOM STYLING
st.markdown("""
<style>
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}
.metric-card {
    background: #111827;
    padding: 22px;
    border: 1px solid #263449;
    border-radius: 12px;
}
.metric-label {
    color: #9CA3AF;
    font-size: 13px;
    letter-spacing: 1px;
}
.metric-value {
    color: white;
    font-size: 28px;
    font-weight: 700;
    margin-top: 8px;
}
</style>
""", unsafe_allow_html=True)

# HEADER
st.title("◈ NEXUS")
st.caption("BUSINESS INTELLIGENCE & CUSTOMER INTELLIGENCE PLATFORM")

st.divider()

st.subheader("Executive Overview")
st.write(
    "A consolidated view of business performance, "
    "subscription activity and revenue."
)

# KPI CARDS
columns = st.columns(4)

metrics = [
    ("TOTAL REVENUE", f"R{total_revenue:,.0f}"),
    ("TOTAL CUSTOMERS", f"{total_customers:,}"),
    ("ACTIVE SUBSCRIPTIONS", f"{active_subscriptions:,}"),
    ("PAYMENT SUCCESS RATE", f"{payment_success:.1f}%")
]

for column, (label, value) in zip(columns, metrics):
    with column:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">{label}</div>
                <div class="metric-value">{value}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

st.divider()

# REVENUE PERFORMANCE
st.subheader("Revenue Performance")

left, right = st.columns(2)

with left:
    st.markdown("**Monthly Revenue**")

    fig = px.line(
        monthly_revenue,
        x="month",
        y="amount",
        markers=True,
        labels={"month": "Month", "amount": "Revenue (R)"}
    )

    fig.update_layout(template="plotly_dark", height=350)
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.markdown("**Revenue by Subscription Plan**")

    fig = px.bar(
        plan_revenue,
        x="plan_name",
        y="amount",
        labels={"plan_name": "Plan", "amount": "Revenue (R)"}
    )

    fig.update_layout(template="plotly_dark", height=350)
    st.plotly_chart(fig, use_container_width=True)

# BUSINESS INSIGHTS
st.divider()
st.subheader("Business Insights")

left, right = st.columns(2)

with left:
    st.markdown("**Revenue by Country**")

    fig = px.bar(
        country_revenue,
        x="country",
        y="amount",
        labels={"country": "Country", "amount": "Revenue (R)"}
    )

    fig.update_layout(template="plotly_dark", height=350)
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.markdown("**Payment Status Distribution**")

    fig = px.pie(
        payment_status,
        names="status",
        values="count",
        hole=0.55
    )

    fig.update_layout(template="plotly_dark", height=350)
    st.plotly_chart(fig, use_container_width=True)

# FOOTER
st.divider()
st.caption("NEXUS | Executive Intelligence | Powered by SQLite, Python & Streamlit")
