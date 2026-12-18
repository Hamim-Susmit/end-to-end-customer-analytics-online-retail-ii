"""Run only against a fresh, disposable local database."""
import hashlib
import io
import json
import os
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
import psycopg2
from sklearn.metrics import roc_auc_score, root_mean_squared_error, mean_absolute_error

from retail_demo import analyze, cleaning, churn, loader
from retail_ops import operations, excel_report

sys.path.insert(0, str(Path("projects/04_churn_clv").resolve()))
from src.modeling import build_churn_models, build_value_models

TRAIN = pd.Timestamp("2011-06-01")
TEST = pd.Timestamp("2011-09-01")
WINDOW = pd.Timedelta(days=90)
COLS = ["recency_days", "num_invoices", "total_revenue", "avg_order_value",
        "tenure_days", "unique_products", "return_line_rate", "avg_days_between_purchases"]


def snapshot(data, start):
    end = start - pd.Timedelta(nanoseconds=1)
    x = churn.build_customer_features(data, end).set_index("CustomerID")[COLS]
    y = churn.build_time_based_labels(data, end, end + WINDOW).reindex(x.index)
    value = churn.compute_future_revenue(data, end).set_index("CustomerID").iloc[:, 0]
    return x, y, value.reindex(x.index, fill_value=0)


def publish(history, scores):
    url = os.environ["SUPABASE_DB_URL"]
    if psycopg2.extensions.parse_dsn(url).get("host") != "127.0.0.1":
        raise ValueError("Use an isolated loopback PostgreSQL instance")
    with psycopg2.connect(url) as conn, conn.cursor() as cur:
        cur.execute("""CREATE TABLE fact_orders(invoice_no text, invoice_date timestamp,
            customer_id text, country text, stock_code text, description text,
            quantity integer, unit_price numeric)""")
        buf = io.StringIO()
        history[["InvoiceNo", "InvoiceDate", "CustomerID", "Country", "StockCode",
                 "Description", "Quantity", "UnitPrice"]].to_csv(buf, header=False, index=False)
        buf.seek(0)
        cur.copy_expert("COPY fact_orders FROM STDIN WITH CSV", buf)
        for sql in sorted(Path("projects/06_dashboard/sql").glob("*.sql")):
            cur.execute(sql.read_text())
        cur.executemany("INSERT INTO customer_predictions VALUES (%s,%s,%s)", scores)
        cur.execute("SELECT count(*), count(distinct customer_id) FROM vw_customer_master")
        assert cur.fetchone() == (len(scores), len(scores))
        cur.execute("SELECT sum(quantity * unit_price), count(distinct invoice_no) FROM fact_orders")
        revenue, orders = cur.fetchone()
        assert abs(float(revenue) - history.line_revenue.sum()) < 0.01
        assert orders == history.InvoiceNo.nunique()
        return dict(revenue=float(revenue), orders=orders)


def main():
    with ZipFile("retail.zip") as archive:
        book, = [p for p in archive.namelist() if p.lower().endswith(".xlsx")]
        blob = archive.read(book)
    digest = hashlib.sha256(blob).hexdigest()
    print("Workbook SHA256", digest, flush=True)
    reference = json.loads(Path("docs/metrics.json").read_text())
    if digest != reference["sha256"]:
        raise ValueError("UCI workbook changed. Review source before updating the reference.")
    frames = pd.read_excel(io.BytesIO(blob), sheet_name=None, engine="calamine")
    raw = pd.concat(frames.values(), ignore_index=True)
    assert len(raw) == 1067371 and len(frames) == 2
    raw.columns = loader.normalize_columns(raw.columns)
    raw = loader.apply_column_aliases(raw)
    loader.validate_required_columns(raw)
    raw["customer_id"] = raw.customer_id.astype("Int64").astype("string")
    raw["invoice_date"] = pd.to_datetime(raw.invoice_date)
    ops, tables = operations(raw)
    assert ops["paid_units"] > 0 and ops["weighted_selling_price"] > 0
    assert abs(tables["monthly_sales"].gross_revenue.sum() - ops["gross_revenue"]) < 0.01
    assert abs(tables["monthly_sales"].net_revenue.sum() - ops["net_revenue"]) < 0.01
    Path("evidence/operations.xlsx").write_bytes(excel_report(ops, tables))
    Path("evidence/operations.json").write_text(json.dumps(ops, indent=2, allow_nan=False))
    data = raw[loader.REQUIRED_COLUMNS].copy()
    data.columns = ["InvoiceNo", "InvoiceDate", "CustomerID", "StockCode",
                    "Description", "Quantity", "UnitPrice", "Country"]
    data = cleaning.clean_transactions(data.dropna(subset=["InvoiceNo", "InvoiceDate"]))
    assert TRAIN + WINDOW <= TEST and TEST + WINDOW <= data.InvoiceDate.max()
    a, b, c = snapshot(data, TRAIN)
    x, y, v = snapshot(data, TEST)
    risk = build_churn_models(COLS, [])["hist_gradient_boosting"].fit(a, b).predict_proba(x)[:, 1]
    value = build_value_models(COLS, [])["ridge"].fit(a, c).predict(x).clip(min=0)
    baseline = np.full(len(x), c.mean())
    report = dict(sha256=digest, rows=len(raw), train=len(a), test=len(x),
                  inactivity=y.mean(), auc=roc_auc_score(y, risk),
                  recency_auc=roc_auc_score(y, x.recency_days),
                  rmse=root_mean_squared_error(v, value), mean_rmse=root_mean_squared_error(v, baseline),
                  mae=mean_absolute_error(v, value), mean_mae=mean_absolute_error(v, baseline))
    print(json.dumps(report), flush=True)
    history = data[(data.InvoiceDate < TEST) & ~data.is_cancellation & ~data.is_return_line]
    report.update(publish(history, list(zip(x.index.tolist(), risk.tolist(), value.tolist()))))
    _, actions, excluded = analyze(raw, TEST - pd.Timedelta(days=1), 500)
    chosen = actions[actions.selected_under_budget]
    assert len(actions) == len(x) and chosen.action_cost.sum() <= 500.000001
    report.update(excluded=excluded, selected=len(chosen), spend=chosen.action_cost.sum(),
                  simulated_profit=chosen.expected_incremental_profit.sum())
    for key in ("train", "test", "orders", "selected"):
        assert report[key] == reference[key], key
    for key in ("inactivity", "auc", "recency_auc", "rmse", "mae", "revenue", "spend", "simulated_profit"):
        np.testing.assert_allclose(report[key], reference[key], rtol=1e-6, err_msg=key)
    result = json.dumps(report, indent=2, allow_nan=False)
    print(result)
    Path("evidence/metrics.json").write_text(result)


if __name__ == "__main__":
    main()
