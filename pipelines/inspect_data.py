
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"

for file in RAW.glob("*.csv"):
    df = pd.read_csv(file)

    print("\n" + "=" * 45)
    print(f"FILE: {file.name}")
    print(f"ROWS: {len(df):,}")
    print(f"COLUMNS: {len(df.columns)}")

    print("\nMISSING VALUES:")
    print(df.isnull().sum())

    print(f"\nDUPLICATE ROWS: {df.duplicated().sum()}")

    print("\nSAMPLE:")
    print(df.head(3).to_string(index=False))
