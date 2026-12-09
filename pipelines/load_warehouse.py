
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
WAREHOUSE = ROOT / "data" / "warehouse"

WAREHOUSE.mkdir(parents=True, exist_ok=True)

db_path = WAREHOUSE / "nexus.db"
engine = create_engine(f"sqlite:///{db_path}")

datasets = {
    "customers": "customers.csv",
    "plans": "plans.csv",
    "subscriptions": "subscriptions.csv",
    "payments": "payments.csv",
    "customer_outcomes": "customer_outcomes.csv"
}

# Remove the outdated feature table
with engine.begin() as connection:
    connection.execute(text("DROP TABLE IF EXISTS customer_features"))

# Load only approved datasets
for table_name, filename in datasets.items():
    file_path = PROCESSED / filename
    df = pd.read_csv(file_path)

    df.to_sql(table_name, engine, if_exists="replace", index=False)
    print(f"Loaded {table_name}: {len(df):,} rows")

# Verify warehouse tables
with engine.connect() as connection:
    tables = connection.execute(
        text("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            ORDER BY name
        """)
    ).fetchall()

    print("\nWAREHOUSE TABLES:")
    for table in tables:
        print(f"- {table[0]}")

print(f"\nWarehouse created: {db_path}")
