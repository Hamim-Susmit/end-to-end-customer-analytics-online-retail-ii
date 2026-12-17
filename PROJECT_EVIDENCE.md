# Project evidence

Six stages present: EDA, SQL, segmentation, churn/CLV, retention and dashboard. Evaluation code implements classification and regression metrics and permutation importance. The integrated replay is documented below. Authorship remains unverified. AI-assisted restoration; synthetic tests are documented below.


## Advanced validation

Both advanced CI jobs passed on commit `731d8f59f8f52e008c27c937e3a55cb53e47e173`. Job ID 153988180008. Pytest output:

```
2026-12-17T02:22:44.9524320Z 1 passed in 0.04s
```
Synthetic fixtures only; no real-world model accuracy or business impact established.

## Restoration CI after trigger consolidation

GitHub Actions passed on `8b785512221142a49ce687347f13f5171627215d` with one job per workflow.

- [test](https://github.com/Hamim-Susmit/end-to-end-customer-analytics-online-retail-ii/actions/runs/49959597261/job/153991301937) passed
- [advanced](https://github.com/Hamim-Susmit/end-to-end-customer-analytics-online-retail-ii/actions/runs/49959597284/job/153991301911) passed

These checks cover the selected tests and fixtures only. Full production runs remain unverified.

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
