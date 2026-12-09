# NEXUS
### Subscription Revenue Intelligence & Customer Churn Analytics Platform

**An end-to-end analytics platform combining data engineering, SQL analytics, machine learning and executive reporting to examine subscription-business performance and customer retention risk.**

NEXUS transforms raw subscription-business data into a structured analytical environment. It builds a local data warehouse, produces business performance reports, evaluates customer churn risk and presents the results through an interactive executive dashboard.

> **Project status:** Version 1.0 â€” Core pipeline, analytics, model and dashboard implemented.  
> **Data:** 100% synthetic data, generated for this project.

---

## 01. Executive Dashboard

The executive dashboard brings the main business indicators into one reporting environment, allowing users to examine revenue performance, subscription plans, geographic contribution and payment outcomes.

<p align="center">
  <img src="screenshots/05_dashboard/01_executive_dashboard.png" width="100%" alt="NEXUS Executive Dashboard Overview">
</p>

<p align="center">
  <img src="screenshots/05_dashboard/02_revenue_analytics.png" width="100%" alt="NEXUS Revenue Analytics Dashboard">
</p>

<p align="center">
  <img src="screenshots/05_dashboard/03_payment_analytics.png" width="100%" alt="NEXUS Payment and Business Performance Dashboard">
</p>

---

## 02. Business Problem

Subscription businesses generate data across customers, subscriptions, plans and payment transactions. Without a consistent analytical process, it becomes difficult to:

- Establish reliable revenue performance measures.
- Identify which subscription plans contribute the most revenue.
- Understand geographic revenue distribution.
- Monitor payment failures and pending transactions.
- Identify customers who may be at risk of churn.
- Convert operational data into useful management reporting.

NEXUS addresses these requirements through a connected data and analytics workflow.

## 03. Platform Architecture

The platform follows a layered workflow, separating raw data generation, preparation, storage, analysis, modelling and presentation.

```text
                 SYNTHETIC SOURCE DATA
                          |
                          v
                 DATA ENGINEERING
             Inspection, Cleaning, Validation
                          |
                          v
                  PROCESSED DATA
                          |
                          v
                  SQLITE WAREHOUSE
                          |
             +------------+------------+
             |                         |
             v                         v
       SQL ANALYTICS              DATA SCIENCE
       Business Reports           Feature Engineering
       Revenue Analysis           Churn Classification
       Payment Analysis           Risk Prediction
             |                         |
             +------------+------------+
                          |
                          v
                 EXECUTIVE DASHBOARD
                  STREAMLIT + PLOTLY
```

### Engineering approach

- Separate raw and processed datasets to preserve the distinction between source and analytical data.
- Use Python pipelines to automate inspection, cleaning and warehouse loading.
- Store structured datasets in SQLite for repeatable SQL analysis.
- Build customer-level features from historical subscription and payment information.
- Keep model training, prediction and evaluation in separate scripts.
- Validate important data integrity rules through automated tests.

## 04. Dataset Overview

The project uses a synthetic subscription-business dataset designed to represent customers, subscription activity, plans and payment transactions.

| Dataset | Records |
|---|---:|
| Customers | 1,500 |
| Subscriptions | 1,800 |
| Plans | 4 |
| Cleaned payment transactions | 28,611 |
| Customer outcome records | 1,500 |
| Customers labelled as churned | 295 |

### Data engineering

The preparation pipeline includes:

1. Raw dataset inspection.
2. Missing-value assessment.
3. Duplicate transaction identification and removal.
4. Data cleaning and standardisation.
5. Processed CSV generation.
6. SQLite warehouse loading.

The source payment data contained one duplicate transaction, which was removed during cleaning. Customer email records also required missing-value handling.

### Data engineering visuals

**Raw data inspection**

<img src="screenshots/01_data_engineering/01_raw_data_inspection.png" width="100%" alt="Raw data inspection">

**Data cleaning comparison**

<img src="screenshots/01_data_engineering/02_data_cleaning_comparison.png" width="100%" alt="Data cleaning comparison">

**Warehouse architecture**

<img src="screenshots/01_data_engineering/03_sqlite_warehouse_architecture.png" width="100%" alt="SQLite warehouse architecture">

## 05. SQL Business Intelligence

SQL is used to turn the warehouse data into business-level reporting outputs.

The analytics layer contains eight analytical queries:

| Analysis | Business purpose |
|---|---|
| Total revenue | Establish overall successful-payment revenue |
| Monthly revenue | Examine revenue trends over time |
| Revenue by plan | Compare subscription-plan contribution |
| Revenue by country | Examine geographic performance |
| Payment performance | Analyse paid, failed and pending transactions |
| Customer subscription summary | Understand customer subscription activity |
| Top customers by revenue | Identify high-value customers |
| Churn analysis | Examine customer churn distribution |

### Key analytical findings

<text>All monetary values below are based on successful payment transactions in the synthetic dataset.</text>

| Metric | Result |
|---|---:|
| Total revenue | R7,596,343 |
| Paid transactions | 25,007 |
| Failed transactions | 3,023 |
| Pending transactions | 581 |
| Payment success rate | 87.40% |
| Payment failure rate | 10.57% |
| Customer churn rate | 19.67% |

### Revenue by subscription plan

| Plan | Subscriptions | Revenue |
|---|---:|---:|
| Enterprise | 420 | R3,567,045 |
| Premium | 439 | R2,088,765 |
| Standard | 460 | R1,287,331 |
| Basic | 468 | R653,202 |

Enterprise contributes the largest share of revenue despite having fewer subscriptions than the other plans. This makes plan-level revenue analysis important when assessing commercial performance.

### SQL visualisations

**Monthly revenue trend**

<img src="screenshots/03_sql_analytics/01_monthly_revenue.png" width="100%" alt="Monthly revenue trend">

**Revenue by subscription plan**

<img src="screenshots/03_sql_analytics/02_revenue_by_plan.png" width="100%" alt="Revenue by subscription plan">

**Revenue by country**

<img src="screenshots/03_sql_analytics/03_revenue_by_country.png" width="100%" alt="Revenue by country">

## 06. Customer Churn Modelling

The data science component investigates whether customer and payment-history variables can help distinguish customers who are labelled as churned from those who are not.

### Feature engineering

Customer-level features include:

- Customer tenure.
- Number of subscriptions.
- Average and highest monthly subscription price.
- Payment transaction count.
- Total successful payments.
- Failed payment count.
- Payment success rate.
- Customer country.

The model uses the customer outcome label as its target.

### Model design

| Component | Implementation |
|---|---|
| Algorithm | Logistic Regression |
| Preprocessing | StandardScaler and OneHotEncoder |
| Class imbalance | Balanced class weights |
| Train/test split | 80% / 20% |
| Random state | 42 |
| Model pipeline | Scikit-learn |
| Model storage | Joblib |

### Held-out test results

The following metrics come from the model's 300-record held-out test set.

| Metric | Result |
|---|---:|
| Accuracy | 75.67% |
| Precision â€” churn class | 42% |
| Recall â€” churn class | 61% |
| F1-score â€” churn class | 50% |
| ROC-AUC | 0.751 |

The model demonstrates moderate classification performance. Its recall indicates that it identifies some customers in the churn class, while its precision shows that predicted churn cases still include false positives.

**Important:** These results are from a synthetic dataset. They should not be interpreted as evidence of real-world predictive performance.

### Model evaluation visuals

**Confusion matrix**

<img src="screenshots/02_data_science/01_confusion_matrix.png" width="100%" alt="Churn model confusion matrix">

**ROC curve**

<img src="screenshots/02_data_science/02_roc_curve.png" width="100%" alt="Churn model ROC curve">

**Customer churn distribution**

<img src="screenshots/02_data_science/03_churn_distribution.png" width="100%" alt="Customer churn distribution">

**Predicted customer risk distribution**

<img src="screenshots/02_data_science/04_risk_distribution.png" width="100%" alt="Predicted customer risk distribution">

### Prediction interpretation

The prediction pipeline produces a churn probability and a risk category for each customer.

These categories are analytical estimates, not confirmed customer decisions or actual future churn events.

## 07. Data Quality & Testing

Data integrity is important because unreliable source records can undermine both business reporting and model results.

The project includes automated tests covering:

- Unique customer identifiers.
- Unique subscription identifiers.
- Unique payment identifiers.
- Required identifiers and missing values.
- Valid payment-status values.
- Binary customer outcome labels.
- Unique customer outcome records.
- Valid payment-to-subscription references.

<text weight="semibold">Automated test result</text>

<badge color="success">8 tests passed</badge>

<img src="screenshots/04_data_quality/01_data_quality_tests.png" width="100%" alt="NEXUS automated data quality test results">

## 08. Technology Stack

| Area | Technologies |
|---|---|
| Programming | Python |
| Data manipulation | Pandas, NumPy |
| Database | SQLite, SQLAlchemy |
| Business intelligence | SQL |
| Machine learning | Scikit-learn |
| Data visualisation | Plotly |
| Dashboard | Streamlit |
| Model persistence | Joblib |
| Testing | Pytest |
| Development | VS Code, Git |

## 09. Repository Structure

```text
NEXUS/
â”‚
â”œâ”€â”€ analytics/
â”‚   â”œâ”€â”€ business_analysis.sql
â”‚   â”œâ”€â”€ customer_analysis.py
â”‚   â”œâ”€â”€ run_analysis.py
â”‚   â”œâ”€â”€ visualize_data_engineering.py
â”‚   â”œâ”€â”€ visualize_results.py
â”‚   â””â”€â”€ results/
â”‚
â”œâ”€â”€ dashboards/
â”‚   â””â”€â”€ app.py
â”‚
â”œâ”€â”€ data/
â”‚   â”œâ”€â”€ raw/
â”‚   â”œâ”€â”€ processed/
â”‚   â””â”€â”€ warehouse/
â”‚
â”œâ”€â”€ data_science/
â”‚   â”œâ”€â”€ prepare_features.py
â”‚   â”œâ”€â”€ train_model.py
â”‚   â”œâ”€â”€ predict_churn.py
â”‚   â”œâ”€â”€ evaluate_model.py
â”‚   â”œâ”€â”€ visualize_churn.py
â”‚   â””â”€â”€ models/
â”‚
â”œâ”€â”€ pipelines/
â”‚   â”œâ”€â”€ generate_data.py
â”‚   â”œâ”€â”€ inspect_data.py
â”‚   â”œâ”€â”€ clean_data.py
â”‚   â””â”€â”€ load_warehouse.py
â”‚
â”œâ”€â”€ screenshots/
â”‚   â”œâ”€â”€ 01_data_engineering/
â”‚   â”œâ”€â”€ 02_data_science/
â”‚   â”œâ”€â”€ 03_sql_analytics/
â”‚   â”œâ”€â”€ 04_data_quality/
â”‚   â””â”€â”€ 05_dashboard/
â”‚
â”œâ”€â”€ tests/
â”‚   â””â”€â”€ test_data_quality.py
â”‚
â”œâ”€â”€ requirements.txt
â””â”€â”€ README.md
```

## 10. Running the Project

### Environment setup

```bash
git clone YOUR_REPOSITORY_URL
cd NEXUS

python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### Build the data pipeline

Run these commands from the project root:

```bash
python pipelines/generate_data.py
python pipelines/inspect_data.py
python pipelines/clean_data.py
python pipelines/load_warehouse.py
```

### Run SQL analytics

```bash
python analytics/run_analysis.py
python analytics/visualize_results.py
```

### Run the churn modelling pipeline

```bash
python data_science/prepare_features.py
python data_science/train_model.py
python data_science/predict_churn.py
python data_science/evaluate_model.py
python data_science/visualize_churn.py
```

### Launch the dashboard

```bash
python -m streamlit run dashboards/app.py
```

### Run automated tests

```bash
python -m pytest tests -v
```

## 11. Limitations & Future Development

NEXUS is a portfolio analytics project built around synthetic data. Its purpose is to demonstrate technical implementation and analytical reasoning, not to claim production deployment or validated commercial forecasting.

Potential future development includes:

- Testing the pipeline against real-world or anonymised subscription data.
- Introducing scheduled data ingestion and refresh workflows.
- Adding more advanced customer segmentation.
- Improving churn model calibration and evaluation.
- Introducing model monitoring and prediction tracking.
- Expanding dashboard filtering and drill-down capabilities.
- Deploying the dashboard to a hosted environment.

## 12. Project Outcome

NEXUS brings together several disciplines that are often demonstrated separately:

- Data engineering and structured data preparation.
- Relational database design and SQL reporting.
- Customer-level feature engineering.
- Machine learning classification and evaluation.
- Interactive business intelligence reporting.
- Automated data quality testing.

The result is an end-to-end analytical workflow that takes synthetic operational data and turns it into structured business reporting and customer-risk insights.

---


*Built with Python, SQL, SQLite, Scikit-learn, Plotly and Streamlit.*
