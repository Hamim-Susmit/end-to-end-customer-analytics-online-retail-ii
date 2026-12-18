from pathlib import Path
from tempfile import TemporaryDirectory
import streamlit as st
from olist_analytics import analyze, read_dataset, sample

st.title("Brazilian Olist analytics")
upload=st.file_uploader("Olist dataset ZIP",type=["zip"])
if upload is None:
    frames=sample()
    st.info("Synthetic example. Download the official Olist dataset and upload its ZIP.")
else:
    try:
        with TemporaryDirectory() as folder:
            path=Path(folder)/"olist.zip"
            path.write_bytes(upload.getvalue())
            frames,_=read_dataset(path)
    except Exception as exc:
        st.error(f"Could not read dataset: {exc}")
        st.stop()
try:
    metrics,tables=analyze(frames)
except (ValueError, KeyError) as exc:
    st.error(str(exc))
    st.stop()
for col,(label,key) in zip(st.columns(4), [("Delivered orders","delivered_orders_with_items"),("Unique buyers","unique_buyers"),("Order value (BRL)","order_value_brl"),("Repeat buyer rate","repeat_buyer_rate")]):
    value=metrics[key]
    col.metric(label,f"{value:.1%}" if key=="repeat_buyer_rate" else f"{value:,.2f}" if isinstance(value,float) else str(value))
st.caption("Order value includes merchandise plus freight. Reported payments are a separate measure; BRL and GBP are not combined.")
st.line_chart(tables["monthly"],x="month",y="order_value_brl")
for name in ("categories","states","cohorts"):
    st.subheader(name.capitalize())
    st.dataframe(tables[name],hide_index=True)
    st.download_button(f"Export {name} CSV",tables[name].to_csv(index=False),f"olist-{name}.csv","text/csv")
