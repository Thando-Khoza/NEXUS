
from pathlib import Path

import pandas as pd
import plotly.express as px

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "analytics" / "results"
OUTPUT = ROOT / "screenshots" / "03_sql_analytics"

OUTPUT.mkdir(parents=True, exist_ok=True)

# 1. MONTHLY REVENUE
monthly = pd.read_csv(RESULTS / "analysis_02.csv")

fig = px.line(
    monthly,
    x="revenue_month",
    y="monthly_revenue",
    markers=True,
    title="NEXUS | Monthly Revenue Performance",
    labels={
        "revenue_month": "Month",
        "monthly_revenue": "Revenue (R)"
    }
)

fig.update_layout(
    template="plotly_white",
    title_font_size=22,
    height=600,
    font=dict(family="Arial", size=13),
    hovermode="x unified"
)

fig.write_image(OUTPUT / "01_monthly_revenue.png")

# 2. REVENUE BY SUBSCRIPTION PLAN
plans = pd.read_csv(RESULTS / "analysis_03.csv")

fig = px.bar(
    plans.sort_values("total_revenue"),
    x="total_revenue",
    y="plan_name",
    orientation="h",
    text="total_revenue",
    title="NEXUS | Revenue by Subscription Plan",
    labels={
        "total_revenue": "Revenue (R)",
        "plan_name": "Subscription Plan"
    }
)

fig.update_traces(texttemplate="R%{text:,.0f}", textposition="outside")

fig.update_layout(
    template="plotly_white",
    title_font_size=22,
    height=600,
    font=dict(family="Arial", size=13)
)

fig.write_image(OUTPUT / "02_revenue_by_plan.png")

# 3. REVENUE BY COUNTRY
countries = pd.read_csv(RESULTS / "analysis_04.csv")

fig = px.bar(
    countries.sort_values("total_revenue"),
    x="total_revenue",
    y="country",
    orientation="h",
    text="total_revenue",
    title="NEXUS | Revenue by Country",
    labels={
        "total_revenue": "Revenue (R)",
        "country": "Country"
    }
)

fig.update_traces(texttemplate="R%{text:,.0f}", textposition="outside")

fig.update_layout(
    template="plotly_white",
    title_font_size=22,
    height=600,
    font=dict(family="Arial", size=13)
)

fig.write_image(OUTPUT / "03_revenue_by_country.png")

print("\nNEXUS SQL VISUALISATIONS CREATED")
print("=" * 40)

for file in sorted(OUTPUT.glob("*.png")):
    print(file.name)

print(f"\nSaved to: {OUTPUT}")
