"""Operations analytics on normalized Online Retail II invoice lines."""
from io import BytesIO
import numpy as np
import pandas as pd

REQUIRED = {"invoice", "invoice_date", "customer_id", "stock_code", "description", "quantity", "unit_price", "country"}

def operations(raw, countries=None):
    """Paid unit sales, returns, rankings and market comparison; no stock balances."""
    if not REQUIRED <= set(raw):
        raise ValueError(f"Missing columns: {sorted(REQUIRED - set(raw))}")
    df = raw.copy()
    df["invoice_date"] = pd.to_datetime(df.invoice_date, errors="coerce")
    for col in ("quantity", "unit_price"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    for col in ("invoice", "stock_code", "country"):
        df[col] = df[col].astype("string").str.strip().replace("", pd.NA)
    df = df.dropna(subset=["invoice", "invoice_date", "stock_code", "quantity", "unit_price"])
    df = df[np.isfinite(df.quantity) & np.isfinite(df.unit_price) & (df.unit_price > 0) & (df.quantity != 0)].copy()
    excluded = len(raw) - len(df)
    if countries:
        df = df[df.country.isin(countries)].copy()
    df["month"] = df.invoice_date.dt.to_period("M").astype(str)
    df["net_revenue"] = df.quantity * df.unit_price
    purchase = (df.quantity > 0) & ~df.invoice.str.upper().str.startswith("C")
    df["sold_units"] = df.quantity.where(purchase, 0)
    df["gross_revenue"] = df.net_revenue.where(purchase, 0)
    df["returned_units"] = -df.quantity.where(df.quantity < 0, 0)
    df["returns_value"] = -df.net_revenue.where(df.quantity < 0, 0)
    df["purchase_order"] = df.invoice.where(purchase)
    df["purchase_customer"] = df.customer_id.where(purchase)
    groups = ["gross_revenue", "net_revenue", "sold_units", "returned_units", "returns_value"]
    monthly = df.groupby("month")[groups].sum().reset_index()
    products = df.groupby("stock_code").agg(
        description=("description", "last"), gross_revenue=("gross_revenue", "sum"),
        net_revenue=("net_revenue", "sum"), sold_units=("sold_units", "sum"),
        returned_units=("returned_units", "sum"), purchase_orders=("purchase_order", "nunique")).reset_index()
    products = products[products.sold_units > 0]
    markets = df.groupby("country", dropna=False).agg(
        gross_revenue=("gross_revenue", "sum"), net_revenue=("net_revenue", "sum"),
        purchase_orders=("purchase_order", "nunique"), purchase_customers=("purchase_customer", "nunique")).reset_index()
    gross = float(df.gross_revenue.sum())
    sold = float(df.sold_units.sum())
    metrics = dict(valid_lines=len(df), excluded_lines=excluded, gross_revenue=gross,
        net_revenue=float(df.net_revenue.sum()), paid_units=sold,
        purchase_orders=int(df.purchase_order.nunique()), returns_value=float(df.returns_value.sum()),
        weighted_selling_price=gross / sold if sold else None)
    return metrics, {"monthly_sales": monthly, "top_products": products.nlargest(20, "gross_revenue"),
        "low_sales_products": products.nsmallest(20, "sold_units"), "market_comparison": markets}

def excel_report(metrics, tables):
    """Real Excel workbook; aggregate data only, no customer identifiers."""
    result = BytesIO()
    with pd.ExcelWriter(result, engine="openpyxl") as writer:
        pd.DataFrame([metrics]).to_excel(writer, sheet_name="KPIs", index=False)
        for name, table in tables.items():
            table.to_excel(writer, sheet_name=name, index=False)
    return result.getvalue()
