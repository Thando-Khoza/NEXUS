
from pathlib import Path
import sqlite3

import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
DATABASE = ROOT / "data" / "warehouse" / "nexus.db"
OUTPUT = ROOT / "screenshots" / "01_data_engineering"

OUTPUT.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "font.family": "DejaVu Sans",
    "text.color": "#202020",
    "axes.labelcolor": "#404040",
    "xtick.color": "#404040",
    "ytick.color": "#404040",
})


def save_figure(fig, filename):
    fig.savefig(OUTPUT / filename, dpi=220, bbox_inches="tight")
    plt.close(fig)
    print(f"Created: {filename}")


# --------------------------------------------------
# 1. RAW DATA INSPECTION
# --------------------------------------------------

files = sorted(RAW.glob("*.csv"))
profiles = []

for file in files:
    df = pd.read_csv(file)
    profiles.append({
        "dataset": file.stem,
        "rows": len(df),
        "columns": len(df.columns),
        "missing": int(df.isna().sum().sum()),
        "duplicates": int(df.duplicated().sum()),
    })

profile = pd.DataFrame(profiles)

fig, ax = plt.subplots(figsize=(12, 6))
ax.axis("off")
ax.set_title(
    "NEXUS | Raw Data Inspection",
    fontsize=20, fontweight="bold", loc="left", pad=25
)

table_data = [
    [
        row["dataset"].replace("_", " ").title(),
        f'{row["rows"]:,}',
        str(row["columns"]),
        f'{row["missing"]:,}',
        f'{row["duplicates"]:,}',
    ]
    for _, row in profile.iterrows()
]

table = ax.table(
    cellText=table_data,
    colLabels=["Dataset", "Rows", "Columns", "Missing Values", "Duplicates"],
    cellLoc="center",
    colLoc="center",
    loc="center",
)

table.auto_set_font_size(False)
table.set_fontsize(10)
table.scale(1, 2.1)

for (row, col), cell in table.get_celld().items():
    cell.set_edgecolor("#D8D8D8")
    if row == 0:
        cell.set_facecolor("#202020")
        cell.set_text_props(color="white", weight="bold")
    else:
        cell.set_facecolor("#F3F3F3" if row % 2 == 0 else "white")

fig.text(
    0.02, 0.04,
    f"Total datasets: {len(profile)}  |  "
    f"Total raw records: {profile['rows'].sum():,}",
    fontsize=10, color="#555555"
)

save_figure(fig, "01_raw_data_inspection.png")


# --------------------------------------------------
# 2. DATA CLEANING COMPARISON
# --------------------------------------------------

comparisons = []

for raw_file in sorted(RAW.glob("*.csv")):
    processed_file = PROCESSED / raw_file.name

    if not processed_file.exists():
        continue

    before = pd.read_csv(raw_file)
    after = pd.read_csv(processed_file)

    comparisons.append({
        "dataset": raw_file.stem.replace("_", " ").title(),
        "raw_rows": len(before),
        "clean_rows": len(after),
        "raw_missing": int(before.isna().sum().sum()),
        "clean_missing": int(after.isna().sum().sum()),
        "raw_duplicates": int(before.duplicated().sum()),
        "clean_duplicates": int(after.duplicated().sum()),
    })

cleaning = pd.DataFrame(comparisons)

fig, axes = plt.subplots(1, 2, figsize=(13, 6))

fig.suptitle(
    "NEXUS | Data Cleaning Results",
    fontsize=20, fontweight="bold", x=0.05, ha="left"
)

x = range(len(cleaning))
labels = cleaning["dataset"]

axes[0].bar(
    [i - 0.18 for i in x],
    cleaning["raw_rows"],
    width=0.36,
    label="Raw",
    color="#A0A0A0"
)
axes[0].bar(
    [i + 0.18 for i in x],
    cleaning["clean_rows"],
    width=0.36,
    label="Processed",
    color="#202020"
)
axes[0].set_title("Records Before And After Cleaning", fontweight="bold")
axes[0].set_ylabel("Number Of Records")
axes[0].set_xticks(list(x))
axes[0].set_xticklabels(labels, rotation=35, ha="right")
axes[0].legend(frameon=False)
axes[0].grid(axis="y", alpha=0.2)

axes[1].bar(
    [i - 0.18 for i in x],
    cleaning["raw_missing"] + cleaning["raw_duplicates"],
    width=0.36,
    label="Raw issues",
    color="#A0A0A0"
)
axes[1].bar(
    [i + 0.18 for i in x],
    cleaning["clean_missing"] + cleaning["clean_duplicates"],
    width=0.36,
    label="Processed issues",
    color="#202020"
)
axes[1].set_title("Missing Values And Duplicate Rows", fontweight="bold")
axes[1].set_ylabel("Combined Issue Count")
axes[1].set_xticks(list(x))
axes[1].set_xticklabels(labels, rotation=35, ha="right")
axes[1].legend(frameon=False)
axes[1].grid(axis="y", alpha=0.2)

fig.tight_layout(rect=[0, 0, 1, 0.91])
save_figure(fig, "02_data_cleaning_comparison.png")


# --------------------------------------------------
# 3. SQLITE DATA WAREHOUSE SCHEMA
# --------------------------------------------------

connection = sqlite3.connect(DATABASE)
cursor = connection.cursor()

tables = cursor.execute("""
    SELECT name
    FROM sqlite_master
    WHERE type = 'table'
    AND name NOT LIKE 'sqlite_%'
    ORDER BY name
""").fetchall()

table_info = {}
relationships = []

for (table_name,) in tables:
    columns = cursor.execute(
        f'PRAGMA table_info("{table_name}")'
    ).fetchall()

    foreign_keys = cursor.execute(
        f'PRAGMA foreign_key_list("{table_name}")'
    ).fetchall()

    table_info[table_name] = [
        column[1] for column in columns
    ]

    for fk in foreign_keys:
        relationships.append(
            (table_name, fk[3], fk[2], fk[4])
        )

connection.close()

fig, ax = plt.subplots(figsize=(13, 8))
ax.set_xlim(0, 13)
ax.set_ylim(0, 9)
ax.axis("off")

fig.suptitle(
    "NEXUS | SQLite Data Warehouse Architecture",
    fontsize=20, fontweight="bold", x=0.05, ha="left"
)

positions = {
    "customers": (0.7, 5.5),
    "plans": (9.2, 5.5),
    "subscriptions": (4.9, 3.2),
    "payments": (4.9, 0.5),
    "customer_outcomes": (9.2, 0.5),
}

for table_name, columns in table_info.items():
    x_pos, y_pos = positions.get(table_name, (0.7, 0.5))
    shown_columns = columns[:6]

    if len(columns) > 6:
        shown_columns.append("...")

    height = 0.55 + len(shown_columns) * 0.32

    box = FancyBboxPatch(
        (x_pos, y_pos),
        3.1,
        height,
        boxstyle="round,pad=0.08",
        linewidth=1.3,
        edgecolor="#333333",
        facecolor="#F1F1F1",
    )
    ax.add_patch(box)

    ax.text(
        x_pos + 0.15,
        y_pos + height - 0.35,
        table_name.upper(),
        fontsize=10,
        fontweight="bold",
    )

    for index, column in enumerate(shown_columns):
        ax.text(
            x_pos + 0.18,
            y_pos + height - 0.75 - index * 0.32,
            column,
            fontsize=8,
            color="#555555",
        )

for source, source_column, target, target_column in relationships:
    if source not in positions or target not in positions:
        continue

    sx, sy = positions[source]
    tx, ty = positions[target]

    arrow = FancyArrowPatch(
        (sx + 1.55, sy + 0.2),
        (tx + 1.55, ty + 0.2),
        arrowstyle="-|>",
        mutation_scale=12,
        linewidth=1.2,
        color="#777777",
        connectionstyle="arc3,rad=0.12",
    )
    ax.add_patch(arrow)

ax.text(
    0.7, 0.15,
    f"SQLite Warehouse | {len(tables)} Tables | "
    f"{len(relationships)} Foreign-Key Relationships",
    fontsize=10,
    color="#555555",
)

save_figure(fig, "03_sqlite_warehouse_architecture.png")

print("\nDATA ENGINEERING VISUALS COMPLETED")
print(f"Saved to: {OUTPUT}")
