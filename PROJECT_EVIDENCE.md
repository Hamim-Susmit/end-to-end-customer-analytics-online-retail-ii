# Project evidence

Six stages present: EDA, SQL, segmentation, churn/CLV, retention and dashboard. Evaluation code implements classification and regression metrics and permutation importance. Integrated execution and authorship unverified. AI-assisted restoration; synthetic tests are documented below.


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
