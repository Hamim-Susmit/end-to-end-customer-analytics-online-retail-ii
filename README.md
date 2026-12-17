# End-to-End Customer Analytics — Online Retail II

A complete customer analytics suite built on the **Online Retail II** dataset: from EDA → SQL analytics → segmentation → churn & CLV → retention strategy → an interactive dashboard.

## Real-data replay

[Verified GitHub Actions run](https://github.com/Hamim-Susmit/end-to-end-customer-analytics-online-retail-ii/actions/runs/49984541831) · [Metrics](docs/metrics.json) · [Environment](docs/versions.txt) · [Architecture, walkthrough and troubleshooting](docs/replay.md)

The replay read 1,067,371 lines across two UCI worksheets. The June training cohort had 4,933 customers. Of 5,249 September customers, 57.31% made no purchase in the following 90 days.

| Holdout measure | Model | Baseline |
|---|---:|---:|
| No-purchase ROC AUC | 0.7845 | 0.7615 using recency |
| 90-day purchase value MAE | £378.49 | £611.41 using training mean |
| 90-day purchase value RMSE | £1,809.49 | £3,143.78 using training mean |

The model improved ranking by 0.023 AUC on one time split. Large value errors remain. Review expensive offers manually and validate on more periods before relying on forecasts.

The dashboard reconciled 29,850 distinct purchase orders and £14,071,243.84 in gross purchase value through August 31, 2011. The browser ran on an isolated CI host with PostgreSQL 16. No public service was deployed.

![Dashboard overview through August 2011](docs/overview.png)

[Monthly active customers](docs/activity.png) peaked in November 2010. The time series alone cannot establish why.

**Scenario only.** The heuristic policy allocated £500 across 166 customers. Its £8,105.30 expected incremental profit depends on assumed lift and margin. No offers were sent and no causal return was measured.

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

### Review an offer decision

1. Leave the synthetic cutoff at June 30, 2011. The review uses 40 customers and excludes July purchases from scoring.
2. Keep the budget at 25 and gross margin at 30%. Compare the selected count, offer cost and expected incremental profit. Only OptimizedBudget enforces the cap.
3. Move gross margin to 0%. No offers should remain profitable. Restore 30% before exporting the selected actions as JSON.

For CSV input use this header and one row per invoice line.

```csv
invoice,invoice_date,customer_id,stock_code,description,quantity,unit_price,country
```

Use ISO dates and one currency. Include at least two customers with purchases by the cutoff. Blank identifiers, missing dates, non-finite quantities or prices, zero quantities and nonpositive prices are excluded. The exclusion count covers the full upload. A zero selection can mean the cap is too low or expected gains do not cover offer costs.

Run the offline regression suite from the root with `python -m pip install pytest` followed by `python -m pytest -q tests/test_decision_review.py`. These checks use synthetic data. Database tests require the separate PostgreSQL setup in the advanced workflow.

## Quick start

Pick one module and follow its README. Example (Dashboard):

```bash
cd projects/06_dashboard
streamlit run app/Home.py
```

## EDA workbook coverage

Use one input export in the EDA data directory. Excel ingestion validates each nonempty sheet before combining years. Use openpyxl for .xlsx and xlrd for legacy .xls. CSV remains supported. Saved notebook outputs predate this change and need a fresh run with your data.
