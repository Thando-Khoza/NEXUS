
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

SNAPSHOT_DATE = pd.Timestamp("2026-06-30")
OUTCOME_END = pd.Timestamp("2026-09-28")

# 1. Customers
customer_count = 1500

customers = pd.DataFrame({
    "customer_id": [f"C{i:05d}" for i in range(1, customer_count + 1)],
    "name": [f"Customer {i}" for i in range(1, customer_count + 1)],
    "email": [f"customer{i}@example.com" for i in range(1, customer_count + 1)],
    "country": rng.choice(
        ["South Africa", "United Kingdom", "USA", "Australia", "Germany"],
        customer_count
    ),
    "signup_date": pd.to_datetime(
        rng.choice(pd.date_range("2023-01-01", "2025-12-31"), customer_count)
    )
})

# Customer risk influences future churn.
risk_scores = rng.beta(2, 6, customer_count)

# 2. Plans
plans = pd.DataFrame({
    "plan_id": ["P01", "P02", "P03", "P04"],
    "plan_name": ["Basic", "Standard", "Premium", "Enterprise"],
    "monthly_price": [99, 199, 349, 599],
    "billing_cycle": ["Monthly"] * 4
})

plan_prices = dict(zip(plans.plan_id, plans.monthly_price))

# 3. Subscriptions
subscription_count = 1800

subscriptions = pd.DataFrame({
    "subscription_id": [
        f"S{i:05d}" for i in range(1, subscription_count + 1)
    ],
    "customer_id": rng.choice(customers.customer_id, subscription_count),
    "plan_id": rng.choice(plans.plan_id, subscription_count),
    "start_date": pd.to_datetime(
        rng.choice(pd.date_range("2024-01-01", SNAPSHOT_DATE), subscription_count)
    )
})

subscriptions["monthly_price"] = subscriptions["plan_id"].map(plan_prices)
subscriptions["status"] = "Active"

# 4. Historical payments: observation period only
payments = []

for row in subscriptions.itertuples():
    risk = risk_scores[int(row.customer_id[1:]) - 1]

    failure_probability = 0.02 + (0.35 * risk)
    pending_probability = 0.02
    paid_probability = 1 - failure_probability - pending_probability

    month_count = (
        (SNAPSHOT_DATE.year - row.start_date.year) * 12
        + SNAPSHOT_DATE.month - row.start_date.month
    )

    for month in range(month_count + 1):
        payment_date = row.start_date + pd.DateOffset(months=month)

        if payment_date > SNAPSHOT_DATE:
            break

        payment_status = rng.choice(
            ["Paid", "Failed", "Pending"],
            p=[paid_probability, failure_probability, pending_probability]
        )

        payments.append({
            "payment_id": f"PAY{len(payments) + 1:07d}",
            "subscription_id": row.subscription_id,
            "payment_date": payment_date,
            "amount": row.monthly_price,
            "payment_status": payment_status,
            "payment_method": rng.choice(
                ["Card", "EFT", "Debit Order"]
            )
        })

payments = pd.DataFrame(payments)

# 5. Future churn outcomes: after the snapshot
customer_features = []

for customer in customers.itertuples():
    customer_subs = subscriptions[
        subscriptions["customer_id"] == customer.customer_id
    ]

    sub_ids = customer_subs["subscription_id"].tolist()

    customer_payments = payments[
        payments["subscription_id"].isin(sub_ids)
    ]

    failed_payments = int(
        (customer_payments["payment_status"] == "Failed").sum()
    )

    payment_count = len(customer_payments)
    total_paid = float(
        customer_payments.loc[
            customer_payments["payment_status"] == "Paid", "amount"
        ].sum()
    )

    risk = risk_scores[int(customer.customer_id[1:]) - 1]

    churn_probability = 1 / (
        1 + np.exp(
            -(-3.0 + 4.0 * risk + 0.18 * failed_payments)
        )
    )

    churned = int(rng.random() < churn_probability)

    customer_features.append({
        "customer_id": customer.customer_id,
        "failed_payments": failed_payments,
        "payment_count": payment_count,
        "total_paid": total_paid,
        "churned": churned
    })

customer_features = pd.DataFrame(customer_features)

# 6. Data quality issues
customers.loc[5:14, "email"] = None
customers.loc[20:24, "country"] = "south africa"

payments = pd.concat(
    [payments, payments.iloc[[0]]],
    ignore_index=True
)

# 7. Export datasets
datasets = {
    "customers": customers,
    "plans": plans,
    "subscriptions": subscriptions,
    "payments": payments,
    "customer_outcomes": customer_features
}

for name, df in datasets.items():
    df.to_csv(RAW / f"{name}.csv", index=False)

print("NEXUS synthetic data generated successfully.")
print(f"Customers: {len(customers):,}")
print(f"Subscriptions: {len(subscriptions):,}")
print(f"Payments: {len(payments):,}")
print(f"Future churn outcomes: {customer_features['churned'].sum():,}")
print(f"Observation snapshot: {SNAPSHOT_DATE.date()}")
print(f"Future outcome window: {SNAPSHOT_DATE.date()} to {OUTCOME_END.date()}")
print(f"Saved to: {RAW}")
