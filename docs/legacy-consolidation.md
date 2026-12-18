# Retail analytics consolidation

The six standalone Online Retail II projects now have one canonical home. Their original main and restoration branches were checked against the corresponding module.

| Legacy repository | Canonical module |
| --- | --- |
| online-retail-ii-eda | projects/01_eda |
| online-retail-ii-sql-analytics | projects/02_sql_analytics |
| customer-segmentation-lifecycle-analysis | projects/03_segmentation_lifecycle |
| customer-churn-clv-online-retail-ii | projects/04_churn_clv |
| customer-retention-strategy-online-retail-ii | projects/05_retention_strategy |
| customer-intelligence-dashboard-online-retail-ii | projects/06_dashboard |

The consolidation brings across bounded SQL connection time, cutoff-based churn/value feature generation, target and split-flag exclusion, and single-class AUC protection. It also restores omitted tests for SQL execution order and statement splitting, RFM scoring and clustering, cutoff features and model pipelines, budget optimization, and dashboard startup. The existing workbook regression test already covers the legacy workbook test. Existing canonical architecture and the end-to-end replay remain intact.

The standalone Git histories are preserved separately in full Git bundles, including advertised branch and pull-request refs. Git bundles preserve source and Git objects, not GitHub-hosted issue discussions or settings.
