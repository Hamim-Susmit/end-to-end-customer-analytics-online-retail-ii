from pathlib import Path
from tempfile import TemporaryDirectory
import pandas as pd
import streamlit as st
from retail_demo import loader, sample
from retail_ops import operations, excel_report

st.title("UK retail operations")
upload = st.file_uploader("Online Retail II CSV or Excel", type=["csv","xlsx"])
if upload is None:
    raw = sample()
    st.info("Synthetic example. Upload authorized transaction data to analyze actual sales.")
else:
    with TemporaryDirectory() as folder:
        path = Path(folder) / ("retail" + Path(upload.name).suffix.lower())
        path.write_bytes(upload.getvalue())
        raw = loader.load_dataframe(str(path))
countries = st.multiselect("Market filter", sorted(raw.country.dropna().astype(str).unique()))
try:
    metrics,tables = operations(raw, countries)
except (ValueError, KeyError) as exc:
    st.error(str(exc))
    st.stop()
for col,(label,key) in zip(st.columns(4), [("Gross sales","gross_revenue"),("Net transaction value","net_revenue"),("Purchase orders","purchase_orders"),("Paid-unit selling price","weighted_selling_price")]):
    v=metrics[key]
    col.metric(label, "—" if v is None else f"{v:,.2f}" if isinstance(v,float) else str(v))
st.caption("Amounts in input currency (GBP for UCI). Lowest observed paid-unit sales are not inventory turnover; inventory balances are unavailable.")
st.line_chart(tables["monthly_sales"], x="month", y=["gross_revenue","net_revenue"])
for name in ("top_products","low_sales_products","market_comparison"):
    st.subheader(name.replace("_"," ").capitalize())
    st.dataframe(tables[name],hide_index=True)
st.download_button("Export Excel workbook", excel_report(metrics,tables), "retail-operations.xlsx",
                   "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
