"""Offline decision workflow for the existing Online Retail II modules."""
from importlib import import_module
import numpy as np
import pandas as pd

loader = import_module("projects.02_sql_analytics.scripts.load_to_supabase")
lifecycle = import_module("projects.03_segmentation_lifecycle.src.features")
rfm = import_module("projects.03_segmentation_lifecycle.src.rfm")
cleaning = import_module("projects.04_churn_clv.src.cleaning")
churn = import_module("projects.04_churn_clv.src.features")
policy = import_module("projects.05_retention_strategy.src.segmentation")
simulation = import_module("projects.05_retention_strategy.src.simulation")


def sample():
    rows = []
    for i in range(1, 41):
        for j in range(1 + i % 6):
            date = pd.Timestamp("2011-01-01") + pd.Timedelta(days=i*3 + j*9)
            rows.append((f"{i}-{j}", date, str(i), "A", "Tea", 1+i%4, 30+i, "UK"))
        if i % 3:
            rows.append((f"{i}-future", pd.Timestamp("2011-07-15"), str(i), "B", "Coffee", 1, 10, "UK"))
    return pd.DataFrame(rows, columns=loader.REQUIRED_COLUMNS)


def analyze(raw, cutoff, budget, margin=0.30):
    if not 0 <= margin <= 1:
        raise ValueError("Margin must be between 0 and 1.")
    cutoff = pd.Timestamp(cutoff).normalize() + pd.Timedelta(days=1) - pd.Timedelta(nanoseconds=1)
    data = raw.rename(columns={"invoice":"InvoiceNo", "invoice_date":"InvoiceDate",
        "customer_id":"CustomerID", "stock_code":"StockCode", "description":"Description",
        "quantity":"Quantity", "unit_price":"UnitPrice", "country":"Country"}).copy()
    for col in ["Quantity","UnitPrice"]:
        data[col] = pd.to_numeric(data[col], errors="coerce")
        data[col] = data[col].where(np.isfinite(data[col]))
    for col in ["InvoiceNo", "CustomerID"]:
        data[col] = data[col].astype("string").str.strip().replace("", pd.NA)
    data["InvoiceDate"] = pd.to_datetime(data["InvoiceDate"], errors="coerce")
    valid = data.dropna(subset=["InvoiceNo","InvoiceDate","CustomerID","UnitPrice","Quantity"])
    valid = cleaning.clean_transactions(valid[valid.Quantity != 0])
    history = valid[valid.InvoiceDate <= cutoff]
    purchases = history[(~history.is_cancellation) & (~history.is_return_line)]
    if purchases.CustomerID.nunique() < 2:
        raise ValueError("At least two customers with purchases are needed before the cutoff.")
    base = lifecycle.make_customer_table(purchases.rename(columns={"InvoiceNo":"Invoice","line_revenue":"Revenue"}), cutoff)
    scores = rfm.assign_rfm_segments(rfm.score_rfm(base))
    observed = churn.build_customer_features(history, cutoff)
    combined = observed.merge(scores[["CustomerID","RFM_SEGMENT"]], on="CustomerID", validate="one_to_one")
    combined["purchase_span_months"] = (combined.tenure_days / 30).clip(lower=1)
    combined = combined.rename(columns={"CustomerID":"customer_id","num_invoices":"frequency_orders",
                                        "total_revenue":"monetary_total"})
    scored = policy.score_and_segment_customers(combined)
    scenarios, actions = simulation.run_simulation_scenarios(scored, simulation.SimulationConfig(budget=budget, baseline_margin_rate=margin))
    return scenarios, actions, len(data)-len(valid)
