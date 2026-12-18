# Project evidence

PostgreSQL revenue queries aggregate delivered orders and calculate monthly growth using LAG. AOV corrected to revenue divided by distinct orders. Olist dataset is identified in README; row counts and reported revenue not reproduced. No PBIX file found. Resume candidate: Developed PostgreSQL queries for revenue trends, order-level KPIs and growth analysis.

## Verification status
Production runtime, full dataset, results, deployment and original individual/team contributions not verified. This restoration change is AI-assisted and pending review.


## Historical functional CI snapshot

Tested commit: `6bbdb7f4ae5b7de250912c8fdf1291ebbbfc59c8`.

- [functional](https://github.com/Hamim-Susmit/ecommerce-sql-analytics/actions/runs/49958112764/job/153986305106): in_progress
- [functional](https://github.com/Hamim-Susmit/ecommerce-sql-analytics/actions/runs/49958105352/job/153986281320): in_progress

Synthetic fixtures only; no production results or full dataset validation claimed.


## Completed functional validation

Both functional checks succeeded for commit 6bbdb7f4ae5b7de250912c8fdf1291ebbbfc59c8. [CI job](https://github.com/Hamim-Susmit/ecommerce-sql-analytics/actions/runs/49958112764/job/153986305106). Synthetic delivered-order revenue 60, two orders, AOV 30; canceled order excluded. Selected revenue queries executed.

These are synthetic test assertions, not business outcomes.

## Restoration CI after trigger consolidation

GitHub Actions passed on `c13081325c67e7d327d53cc2e8d4f642df04285b` with one job per workflow.

- [functional](https://github.com/Hamim-Susmit/ecommerce-sql-analytics/actions/runs/49959483181/job/153990917072) passed
- [validate](https://github.com/Hamim-Susmit/ecommerce-sql-analytics/actions/runs/49959483078/job/153990916648) passed

These checks cover the selected tests and fixtures only. Full production runs remain unverified.
