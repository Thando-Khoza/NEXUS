
from pathlib import Path
import joblib
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    roc_auc_score
)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed" / "customer_features.csv"
MODEL_DIR = ROOT / "data_science" / "models"
MODEL_PATH = MODEL_DIR / "churn_model.joblib"

df = pd.read_csv(DATA)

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

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

preprocessor = ColumnTransformer([
    (
        "country",
        OneHotEncoder(handle_unknown="ignore"),
        categorical_features
    ),
    (
        "numeric",
        StandardScaler(),
        numeric_features
    )
])

model = Pipeline([
    ("preprocessor", preprocessor),
    (
        "classifier",
        LogisticRegression(
            max_iter=1000,
            class_weight="balanced",
            random_state=42
        )
    )
])

# Train model
model.fit(X_train, y_train)

# Evaluate model
predictions = model.predict(X_test)
probabilities = model.predict_proba(X_test)[:, 1]

accuracy = accuracy_score(y_test, predictions)
roc_auc = roc_auc_score(y_test, probabilities)

# Save trained model
MODEL_DIR.mkdir(parents=True, exist_ok=True)
joblib.dump(model, MODEL_PATH)

print("\nNEXUS CUSTOMER CHURN MODEL")
print("=" * 45)

print(f"Total records: {len(df):,}")
print(f"Training records: {len(X_train):,}")
print(f"Testing records: {len(X_test):,}")

print(f"\nAccuracy: {accuracy:.2%}")
print(f"ROC-AUC: {roc_auc:.3f}")

print("\nCLASSIFICATION REPORT")
print(classification_report(
    y_test,
    predictions,
    zero_division=0
))

print("CONFUSION MATRIX")
print(confusion_matrix(y_test, predictions))

print("\nMODEL SAVED SUCCESSFULLY")
print(f"Location: {MODEL_PATH}")
