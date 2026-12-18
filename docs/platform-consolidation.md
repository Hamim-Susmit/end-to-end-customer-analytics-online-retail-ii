# Consolidation provenance

| Former repository | Canonical location |
|---|---|
| end-to-end-customer-analytics-online-retail-ii | Existing root and projects 01–06 |
| ecommerce-sql-analytics | projects/07_olist_analytics, projects/08_telco_churn_example, olist_analytics.py, olist_sql_replay.py |
| inventory-sales-analysis | retail_ops.py, platform_pages/operations.py, existing segmentation/retention modules |
| AI-Powered-Retail-Analytics-Decision-Platform | Existing ML and decision-review features; no implemented code existed on private main |

The original Olist restoration branch SQL, utility scripts, tests and separate Telco example are retained. The new Olist pipeline counts stable buyers and avoids payment/review fan-out. Inventory calculations use the existing workbook normalization covering both worksheets, paid unit revenue, returned unit value and product identifiers. Country comparison and aggregate XLSX exports replace standalone CSV scripts; customer-level retention exports remain in the existing decision review.

Historical promotional README claims, generated exports and raw datasets are not carried into the public platform. Legacy Git bundles preserve the original commits and branches separately. The original private repository had a placeholder and an audit note; no private content was moved into the public application. Original GitHub issue discussions, secrets, settings and workflow logs are not part of Git bundles.

The independent Olist and UK currency units are not added together; Olist repeat purchasing is not treated as Telco subscription churn. The legacy standalone SQL example queries beyond those exercised by the replay are not claimed as production validated.
