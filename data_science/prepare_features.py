

from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "warehouse" / "nexus.db"
OUTPUT = ROOT / "data" / "processed" / "customer_features.csv"

SNAPSHOT_DATE = pd.Timestamp("2026-06-30")

engine = create_engine(f"sqlite:///{DB}")

# Load historical data
customers = pd.read_sql("SELECT * FROM customers", engine)
subscriptions = pd.read_sql("SELECT * FROM subscriptions", engine)
payments = pd.read_sql("SELECT * FROM payments", engine)
outcomes = pd.read_sql("SELECT * FROM customer_outcomes", engine)

# Convert dates
customers["signup_date"] = pd.to_datetime(customers["signup_date"])
subscriptions["start_date"] = pd.to_datetime(subscriptions["start_date"])
payments["payment_date"] = pd.to_datetime(payments["payment_date"])

# Keep historical records only
subscriptions = subscriptions[
    subscriptions["start_date"] <= SNAPSHOT_DATE
]

payments = payments[
    payments["payment_date"] <= SNAPSHOT_DATE
]

# Subscription features
subscription_features = subscriptions.groupby("customer_id").agg(
    subscription_count=("subscription_id", "nunique"),
    average_monthly_price=("monthly_price", "mean"),
    highest_monthly_price=("monthly_price", "max")
).reset_index()

# Payment features
payment_features = payments.groupby("subscription_id").agg(
    payment_count=("payment_id", "count"),
    total_paid=("amount", lambda x: x[payments.loc[x.index, "payment_status"] == "Paid"].sum()),
    failed_payments=("payment_status", lambda x: (x == "Failed").sum()),
    successful_payments=("payment_status", lambda x: (x == "Paid").sum())
).reset_index()

# Connect payment features to customers
payment_features = payment_features.merge(
    subscriptions[["subscription_id", "customer_id"]],
    on="subscription_id",
    how="left"
)

payment_features = payment_features.groupby("customer_id").agg(
    payment_count=("payment_count", "sum"),
    total_paid=("total_paid", "sum"),
    failed_payments=("failed_payments", "sum"),
    successful_payments=("successful_payments", "sum")
).reset_index()

# Combine historical customer features
df = customers.merge(
    subscription_features,
    on="customer_id",
    how="left"
)

df = df.merge(
    payment_features,
    on="customer_id",
    how="left"
)

# Add future churn target separately
df = df.merge(
    outcomes[["customer_id", "churned"]],
    on="customer_id",
    how="inner"
)

# Fill missing historical activity
numeric_columns = [
    "subscription_count",
    "average_monthly_price",
    "highest_monthly_price",
    "payment_count",
    "total_paid",
    "failed_payments",
    "successful_payments"
]

df[numeric_columns] = df[numeric_columns].fillna(0)

# Historical customer tenure
df["tenure_days"] = (
    SNAPSHOT_DATE - df["signup_date"]
).dt.days

# Payment success rate
df["payment_success_rate"] = (
    df["successful_payments"] /
    df["payment_count"].replace(0, pd.NA)
).fillna(0)

# Keep model-ready columns
df = df[[
    "customer_id",
    "country",
    "tenure_days",
    "subscription_count",
    "average_monthly_price",
    "highest_monthly_price",
    "payment_count",
    "total_paid",
    "failed_payments",
    "payment_success_rate",
    "churned"
]]

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUTPUT, index=False)

print("NEXUS CUSTOMER FEATURES CREATED")
print("-" * 40)
print(f"Customers: {len(df):,}")
print(f"Churned: {df['churned'].sum():,}")
print(f"Not churned: {(df['churned'] == 0).sum():,}")
print(f"Duplicate customers: {df['customer_id'].duplicated().sum()}")
print(f"Missing values: {df.isna().sum().sum()}")
print(f"Saved to: {OUTPUT}")
