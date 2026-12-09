
from pathlib import Path

import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

DATA = ROOT / "data" / "processed" / "customer_features.csv"
MODEL_PATH = ROOT / "data_science" / "models" / "churn_model.joblib"
OUTPUT = ROOT / "data" / "processed" / "churn_predictions.csv"

# Load data and trained model
df = pd.read_csv(DATA)
model = joblib.load(MODEL_PATH)

# Select the same features used during training
features = [
    "country",
    "tenure_days",
    "subscription_count",
    "average_monthly_price",
    "highest_monthly_price",
    "payment_count",
    "total_paid",
    "failed_payments",
    "payment_success_rate"
]

X = df[features]

# Generate predictions
df["churn_probability"] = model.predict_proba(X)[:, 1]
df["predicted_churn"] = model.predict(X)

# Assign risk categories
df["risk_level"] = pd.cut(
    df["churn_probability"],
    bins=[-0.01, 0.30, 0.60, 1.00],
    labels=["Low", "Medium", "High"]
)

# Save predictions
OUTPUT.parent.mkdir(parents=True, exist_ok=True)

df[[
    "customer_id",
    "country",
    "churn_probability",
    "predicted_churn",
    "risk_level"
]].to_csv(OUTPUT, index=False)

# Display results
print("\nNEXUS CUSTOMER CHURN PREDICTIONS")
print("=" * 45)

print(f"Customers analysed: {len(df):,}")
print(f"Predicted churn: {df['predicted_churn'].sum():,}")

print("\nRISK DISTRIBUTION")
print(df["risk_level"].value_counts().sort_index())

print("\nTOP 10 HIGH-RISK CUSTOMERS")
print(
    df.sort_values("churn_probability", ascending=False)[[
        "customer_id",
        "country",
        "churn_probability",
        "risk_level"
    ]].head(10).to_string(index=False)
)

print(f"\nPredictions saved to: {OUTPUT}")
