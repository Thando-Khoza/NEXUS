
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "warehouse" / "nexus.db"

engine = create_engine(f"sqlite:///{DB_PATH}")


def load_table(table_name):
    return pd.read_sql_table(table_name, engine)


def test_customer_ids_are_unique():
    customers = load_table("customers")
    assert customers["customer_id"].is_unique


def test_subscription_ids_are_unique():
    subscriptions = load_table("subscriptions")
    assert subscriptions["subscription_id"].is_unique


def test_payment_ids_are_unique():
    payments = load_table("payments")
    assert payments["payment_id"].is_unique


def test_required_ids_are_not_missing():
    for table, column in [
        ("customers", "customer_id"),
        ("subscriptions", "subscription_id"),
        ("payments", "payment_id"),
        ("customer_outcomes", "customer_id"),
    ]:
        df = load_table(table)
        assert df[column].notna().all()


def test_payment_status_values_are_valid():
    payments = load_table("payments")
    allowed = {"Paid", "Failed", "Pending"}

    assert set(payments["payment_status"].unique()).issubset(allowed)


def test_customer_outcomes_are_binary():
    outcomes = load_table("customer_outcomes")

    assert set(outcomes["churned"].unique()).issubset({0, 1})


def test_customer_outcomes_have_unique_customers():
    outcomes = load_table("customer_outcomes")
    assert outcomes["customer_id"].is_unique


def test_payment_subscriptions_exist():
    payments = load_table("payments")
    subscriptions = load_table("subscriptions")

    valid_ids = set(subscriptions["subscription_id"])
    payment_ids = set(payments["subscription_id"])

    assert payment_ids.issubset(valid_ids)
