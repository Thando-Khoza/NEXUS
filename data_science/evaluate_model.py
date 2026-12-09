
from pathlib import Path

import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    classification_report
)

ROOT = Path(__file__).resolve().parents[1]

FEATURES = ROOT / "data" / "processed" / "customer_features.csv"
PREDICTIONS = ROOT / "data" / "processed" / "churn_predictions.csv"
OUTPUT = ROOT / "data" / "processed" / "model_evaluation.csv"

actual = pd.read_csv(FEATURES)[["customer_id", "churned"]]
predicted = pd.read_csv(PREDICTIONS)

results = actual.merge(predicted, on="customer_id")

y_true = results["churned"]
y_pred = results["predicted_churn"]
y_probability = results["churn_probability"]

metrics = {
    "accuracy": accuracy_score(y_true, y_pred),
    "precision": precision_score(y_true, y_pred, zero_division=0),
    "recall": recall_score(y_true, y_pred, zero_division=0),
    "f1_score": f1_score(y_true, y_pred, zero_division=0),
    "roc_auc": roc_auc_score(y_true, y_probability)
}

print("\nNEXUS MODEL EVALUATION")
print("=" * 45)

for metric, value in metrics.items():
    print(f"{metric.replace('_', ' ').title()}: {value:.3f}")

print("\nCONFUSION MATRIX")
print(confusion_matrix(y_true, y_pred))

print("\nCLASSIFICATION REPORT")
print(classification_report(y_true, y_pred, zero_division=0))

# Save evaluation metrics
pd.DataFrame(
    [{"metric": key, "value": value} for key, value in metrics.items()]
).to_csv(OUTPUT, index=False)

print(f"\nEvaluation saved to: {OUTPUT}")
print(f"Customers evaluated: {len(results):,}")
