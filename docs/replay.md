# Reproduce the Online Retail II review

## Architecture

```mermaid
flowchart TD
    U[UCI workbook] --> N[Normalize both sheets]
    N --> H[Purchase and return history]
    H --> T[June training cohort]
    H --> V[September evaluation cohort]
    T --> M[Boosted classifier and ridge regression]
    M --> E[Holdout metrics]
    V --> E
    V --> P[(PostgreSQL 16)]
    M --> P
    P --> D[Streamlit overview]
    D --> C[Chromium checks and screenshots]
    N --> R[RFM and heuristic offer simulation]
    R --> B[Budget and profit scenario]
```

The replay uses the loader's column mapping, the churn module's cleaning, features and models, the dashboard SQL views and the offline retention workflow. The retention simulation uses its own heuristic scores. The trained model outputs populate the dashboard. Historical notebook cells and external Supabase deployments are outside this run.

## Run from a clean checkout

Use Linux, Python 3.11, a fresh local PostgreSQL 16 database and a Chromium-compatible environment. Run from the repository root. The GitHub workflow supplies an ephemeral database. For local use set `SUPABASE_DB_URL` to your **empty** database with host `127.0.0.1`. Keep credentials outside Git. Use a separate empty database for each attempt. The script creates tables and refuses an existing fact table.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-replay.txt
python -m playwright install --with-deps chromium
mkdir -p evidence
curl -fL --retry 3 'https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip' -o retail.zip
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -m pip freeze > evidence/versions.txt
python -m pytest -q tests/test_replay.py tests/test_decision_review.py
python replay.py
python -m streamlit run projects/06_dashboard/app/Home.py --server.address=127.0.0.1 --server.port=8501
```

In another terminal activate the same environment and run `python capture.py`. Inspect `evidence/metrics.json`, `overview.png`, `activity.png` and `versions.txt` under `evidence/`. For CI use the retail-evidence artifact on the UCI replay run. Do not publish the workbook, credentials or individual customer exports.

Source — [Daqing Chen, Online Retail II, UCI Machine Learning Repository](https://doi.org/10.24432/C5CG6D), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This analysis combines worksheets, filters records and derives aggregate metrics.

## Data dictionary

| Field | Grain and interpretation |
|---|---|
| invoice / invoice_no | Basket identifier. A C prefix denotes cancellation. |
| invoice_date | Transaction timestamp, interpreted as supplied without timezone conversion. |
| customer_id | Customer key. Missing IDs are excluded from customer modeling. |
| stock_code, description | Product identifier and item description. |
| country | Invoice country. Dashboard customer country uses most distinct invoices, breaking ties alphabetically. |
| quantity, unit_price | Signed units and GBP per unit. Prices must be positive. |
| line_revenue | Positive purchase amount in GBP. Cancellations and returns contribute zero to gross purchase value. |
| recency_days, tenure_days | Days since last purchase at snapshot and days between first and last purchase. Dashboard recency uses the latest loaded order date. |
| num_invoices, total_revenue, avg_order_value | Distinct purchase baskets, gross GBP and gross GBP per basket. |
| unique_products, return_line_rate | Distinct purchased SKUs and fraction of cleaned lines with negative quantity. |
| avg_days_between_purchases | Mean gap between invoice events. Missing gaps use the training median. |
| churn_prob | Estimated probability of no qualifying purchase during the next 90 days. |
| clv | Nonnegative forecast of gross 90-day purchase value in GBP. Lifetime profit is unknown. |
| selected_under_budget | Binary allocation constrained by positive expected profit and the offer budget. |
| expected_incremental_profit | Scenario gain after action cost, based on assumed margin and lift. |

## Evaluation design

Features use only orders before June 1 or September 1, 2011. Each cohort contains prior purchasers. Outcomes include the snapshot day and exclude day 90. June outcomes end before September scoring. Existing customers can recur across snapshots. This evaluates repeat scoring over time, not cold-start prediction. The model never sees identifiers or future revenues as inputs. The benchmark ranks inactivity by recency and predicts value with the training cohort mean. The classifier uses histogram gradient boosting. Ridge forecasts are clipped at zero. The seed is 42.

## Five-minute walkthrough

1. Open Overview with all countries and segments. Compare gross GBP and order count with the replay report. These totals cover purchase history through August 31, 2011.
2. Choose a country and inspect the monthly trend. The date filter selects customers by last purchase and includes their full loaded history.
3. Open Segments and Risk Value. Inspect customers with high inactivity probability and high 90-day value. Treat scores as prioritization signals.
4. Start `python -m streamlit run decision_review.py --server.port=8502` separately. This defaults to the synthetic example. Set margin to zero and confirm spend falls to zero. Reset margin to 30% and compare budgets.
5. Before sending any offers, randomize eligible customers into treatment and holdout groups. Compare contribution after refunds, discounts and delivery costs per assigned customer over 90 days. Report uncertainty and monitor opt-outs.

## Troubleshooting

| Symptom | Check |
|---|---|
| Download failure or invalid ZIP | Check access to UCI and retry. Verify the workbook digest and two sheets before comparing results. |
| Missing calamine or sklearn import | Activate the same Python 3.11 environment used to install requirements-replay.txt. |
| Connection refused | Verify PostgreSQL is listening on loopback, credentials are valid and the selected database is empty. |
| Relation already exists | Point the replay at another empty database. Never reuse production tables. |
| Empty dashboard | Check the app inherited the same database URL, then reset all filters. Query results cache for ten minutes. |
| Browser cannot start | Install Chromium and OS dependencies with the Playwright command above. Check port 8501 and the /_stcore/health endpoint. |
| Revenue mismatch | Compare the same workbook hash, purchase-only history, cutoff and filters. Revenue excludes returns and is not net sales. |
| Solver error | Check finite inputs, a nonnegative budget and the installed SciPy version. Do not substitute a partial allocation. |

Workbook SHA-256: `bcbe73b35f5b7babf197fb0cb983a11f5d9ff929078d4aa53d171b1f2df2e980`. The pinned run excludes 243,078 lines from the decision review before its history cutoff is applied. See [metrics](metrics.json) for the reference values. A digest mismatch requires checking the upstream release before changing the reference.
