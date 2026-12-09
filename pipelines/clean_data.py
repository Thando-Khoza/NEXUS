
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
PROCESSED.mkdir(parents=True, exist_ok=True)

# Load raw datasets
customers = pd.read_csv(RAW / "customers.csv")
plans = pd.read_csv(RAW / "plans.csv")
subscriptions = pd.read_csv(RAW / "subscriptions.csv")
payments = pd.read_csv(RAW / "payments.csv")
outcomes = pd.read_csv(RAW / "customer_outcomes.csv")

# Clean customers
customers["country"] = customers["country"].str.strip().str.title()
customers["email"] = customers["email"].str.strip().str.lower()
customers["signup_date"] = pd.to_datetime(customers["signup_date"])

# Clean plans
plans["plan_name"] = plans["plan_name"].str.strip().str.title()

# Clean subscriptions
subscriptions["start_date"] = pd.to_datetime(subscriptions["start_date"])
subscriptions["status"] = subscriptions["status"].str.strip().str.title()

# Clean payments
payments["payment_date"] = pd.to_datetime(payments["payment_date"])
payments["payment_status"] = payments["payment_status"].str.strip().str.title()
payments["payment_method"] = payments["payment_method"].str.strip().str.title()
payments = payments.drop_duplicates(subset=["payment_id"])

# Clean future churn outcomes
outcomes["churned"] = outcomes["churned"].astype(int)

# Keep only the target label in the outcome dataset
outcomes = outcomes[["customer_id", "churned"]]

# Save processed datasets
datasets = {
    "customers": customers,
    "plans": plans,
    "subscriptions": subscriptions,
    "payments": payments,
    "customer_outcomes": outcomes
}

for name, df in datasets.items():
    df.to_csv(PROCESSED / f"{name}.csv", index=False)
    print(f"{name}: {len(df):,} rows saved")

print("\nData cleaning completed successfully.")
print(f"Processed files saved to: {PROCESSED}")
