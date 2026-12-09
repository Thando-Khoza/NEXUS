
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine

ROOT = Path(__file__).resolve().parents[1]

DB_PATH = ROOT / "data" / "warehouse" / "nexus.db"
SQL_PATH = ROOT / "analytics" / "business_analysis.sql"
OUTPUT_DIR = ROOT / "analytics" / "results"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

engine = create_engine(f"sqlite:///{DB_PATH}")

sql_script = SQL_PATH.read_text(encoding="utf-8")
queries = [
    query.strip()
    for query in sql_script.split(";")
    if query.strip()
]

print("\nNEXUS BUSINESS INTELLIGENCE")
print("=" * 45)

for number, query in enumerate(queries, start=1):
    result = pd.read_sql_query(query, engine)

    output_file = OUTPUT_DIR / f"analysis_{number:02d}.csv"
    result.to_csv(output_file, index=False)

    print(f"\nAnalysis {number}: {len(result):,} rows")
    print(result.head(5).to_string(index=False))
    print(f"Saved: {output_file.name}")

engine.dispose()

print("\nALL SQL ANALYSES COMPLETED")
print(f"Results folder: {OUTPUT_DIR}")

