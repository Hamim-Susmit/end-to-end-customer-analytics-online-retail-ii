# Brazilian Olist SQL analytics

Source: [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). Anonymized Brazilian marketplace data; retain its source attribution and license. Download the ZIP from Kaggle and keep it outside Git.

From the root:
```bash
python -m pip install -r requirements-demo.txt sqlparse
python olist_analytics.py /path/to/olist.zip
OLIST_DB_URL=postgresql://postgres:test@127.0.0.1:5432/olist python olist_sql_replay.py /path/to/olist.zip
streamlit run retail_platform.py
```

Use a disposable local PostgreSQL database for the SQL replay. It builds an isolated schema in a transaction, copies the selected source columns, compares the delivered-item view and revenue KPIs with the pandas calculation, and rolls back. Customer counts use the stable `customer_unique_id`; payment and review records are aggregated before joining item rows. Order-level payment totals on the item view are repeated attributes, not additive item metrics.

The remaining migrated exploratory SQL and Python scripts are reference analyses, not independently validated production services. Previous README claims about revenue and retention were not reproduced, so they are not asserted here. The adjacent Telco example is not trained on Olist.

The supported dashboard reports delivered merchandise and freight in BRL, order and unique-buyer counts, repeat buying, category and state breakdowns, and cohort retention. Payments are reported separately. No currency conversion or cross-dataset customer joining is performed.
