# End-to-End Customer Analytics — Online Retail II

A complete customer analytics suite built on the **Online Retail II** dataset: from EDA → SQL analytics → segmentation → churn & CLV → retention strategy → an interactive dashboard.

## What’s inside

| Module | Folder | What it does |
|---|---|---|
| 1) EDA | `projects/01_eda/` | Data cleaning + exploratory insights (seasonality, returns, geography, revenue concentration) |
| 2) SQL Analytics | `projects/02_sql_analytics/` | Postgres/Supabase-ready analytics layer (views + business queries) |
| 3) Segmentation | `projects/03_segmentation_lifecycle/` | RFM + lifecycle segmentation with recommendations |
| 4) Churn + CLV | `projects/04_churn_clv/` | Churn risk + value proxy modeling; generates an action list |
| 5) Retention Strategy | `projects/05_retention_strategy/` | Campaign simulation + budget allocation + prioritized targets |
| 6) Dashboard | `projects/06_dashboard/` | Streamlit customer intelligence dashboard (segments, risk/value, drilldown) |

## Run a decision review without credentials

Use Python 3.11 in an isolated environment. From the repository root run

```bash
python -m pip install -r requirements-demo.txt
python -m streamlit run decision_review.py
```

Start with the synthetic example and change the offer budget from 25 to 0. Check the selected count, compare the unconstrained policies and export the chosen actions. To replay your own authorized data locally, load a CSV or XLSX in the Online Retail II format. All amounts use the input currency. Keep real customer data and exports private.

The review combines the SQL project's file normalization, RFM segmentation, historical purchase features and binary budget optimization. It uses heuristic risk and value ranks. It does not train a new model or write to PostgreSQL. The separate PostgreSQL dashboard below requires its own database. Suggested offers are illustrative. Their lift is assumed and would require an experiment to validate.

## Quick start

Pick one module and follow its README. Example (Dashboard):

```bash
cd projects/06_dashboard
streamlit run app/Home.py
```

## EDA workbook coverage

Use one input export in the EDA data directory. Excel ingestion validates each nonempty sheet before combining years. Use openpyxl for .xlsx and xlrd for legacy .xls. CSV remains supported. Saved notebook outputs predate this change and need a fresh run with your data.
