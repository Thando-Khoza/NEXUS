
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import joblib

from sklearn.metrics import confusion_matrix, roc_curve, roc_auc_score

ROOT = Path(__file__).resolve().parents[1]

DATA = ROOT / "data" / "processed"
MODEL_PATH = ROOT / "data_science" / "models" / "churn_model.joblib"
OUTPUT = ROOT / "screenshots" / "02_data_science"

OUTPUT.mkdir(parents=True, exist_ok=True)

# Load customer features and trained model
df = pd.read_csv(DATA / "customer_features.csv")
model = joblib.load(MODEL_PATH)

categorical_features = ["country"]
numeric_features = [
    "tenure_days",
    "subscription_count",
    "average_monthly_price",
    "highest_monthly_price",
    "payment_count",
    "total_paid",
    "failed_payments",
    "payment_success_rate"
]

features = categorical_features + numeric_features

X = df[features]
y = df["churned"]

# Recreate the original test split
from sklearn.model_selection import train_test_split

_, X_test, _, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

predictions = model.predict(X_test)
probabilities = model.predict_proba(X_test)[:, 1]

# 1. CONFUSION MATRIX
cm = confusion_matrix(y_test, predictions)

plt.figure(figsize=(8, 6))
sns.heatmap(
    cm,
    annot=True,
    fmt="d",
    cmap="Blues",
    xticklabels=["Not Churned", "Churned"],
    yticklabels=["Not Churned", "Churned"]
)
plt.title("NEXUS | Customer Churn Confusion Matrix")
plt.xlabel("Predicted Outcome")
plt.ylabel("Actual Outcome")
plt.tight_layout()
plt.savefig(OUTPUT / "01_confusion_matrix.png", dpi=300)
plt.close()

# 2. ROC CURVE
fpr, tpr, _ = roc_curve(y_test, probabilities)
auc = roc_auc_score(y_test, probabilities)

plt.figure(figsize=(8, 6))
plt.plot(fpr, tpr, label=f"ROC-AUC = {auc:.3f}")
plt.plot([0, 1], [0, 1], linestyle="--", label="Baseline")
plt.title("NEXUS | Churn Model ROC Curve")
plt.xlabel("False Positive Rate")
plt.ylabel("True Positive Rate")
plt.legend()
plt.tight_layout()
plt.savefig(OUTPUT / "02_roc_curve.png", dpi=300)
plt.close()

# 3. CUSTOMER CHURN DISTRIBUTION
churn_counts = df["churned"].map({
    0: "Not Churned",
    1: "Churned"
}).value_counts()

plt.figure(figsize=(8, 6))
plt.pie(
    churn_counts.values,
    labels=churn_counts.index,
    autopct="%1.1f%%",
    startangle=90
)
plt.title("NEXUS | Customer Churn Distribution")
plt.tight_layout()
plt.savefig(OUTPUT / "03_churn_distribution.png", dpi=300)
plt.close()

# 4. CUSTOMER RISK DISTRIBUTION
risk = pd.read_csv(DATA / "churn_predictions.csv")

risk_counts = risk["risk_level"].value_counts().reindex(
    ["Low", "Medium", "High"],
    fill_value=0
)

plt.figure(figsize=(8, 6))
sns.barplot(
    x=risk_counts.index,
    y=risk_counts.values
)
plt.title("NEXUS | Customer Churn Risk Distribution")
plt.xlabel("Risk Level")
plt.ylabel("Number of Customers")
plt.tight_layout()
plt.savefig(OUTPUT / "04_risk_distribution.png", dpi=300)
plt.close()

print("\nNEXUS CHURN VISUALISATIONS CREATED")
print("=" * 45)

for file in sorted(OUTPUT.glob("*.png")):
    print(file.name)

print(f"\nSaved to: {OUTPUT}")
