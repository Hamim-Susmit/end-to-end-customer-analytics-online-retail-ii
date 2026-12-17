"""Run with streamlit run decision_review.py from the repository root."""
from pathlib import Path
from tempfile import TemporaryDirectory
import pandas as pd
import streamlit as st
from retail_demo import analyze, loader, sample

st.set_page_config(page_title="Retention review", layout="wide")
st.title("Retention decision review")
st.caption("RFM segments and a budget-constrained offer simulation. Lift and margin are assumptions. No campaigns are sent.")
source = st.file_uploader("Optional local retail export", type=["csv","xlsx"])
try:
    if source is None:
        raw = sample()
        st.info("Synthetic example · 40 customers. No production outcomes.")
    else:
        with TemporaryDirectory() as directory:
            path = Path(directory) / ("transactions" + Path(source.name).suffix.lower())
            path.write_bytes(source.getbuffer())
            raw = loader.load_dataframe(str(path))
    dates = pd.to_datetime(raw.invoice_date, errors="coerce").dropna()
    if dates.empty:
        raise ValueError("Provide at least one valid invoice date.")
    default = pd.Timestamp("2011-06-30") if source is None else dates.max()
    cutoff = st.sidebar.date_input("Include purchases through", value=default.date(),
        min_value=dates.min().date(), max_value=dates.max().date())
    budget = st.sidebar.number_input("Offer budget", min_value=0.0, value=25.0, step=5.0)
    margin = st.sidebar.slider("Gross margin (%)", 0, 100, 30)
    summary, actions, rejected = analyze(raw, cutoff, budget, margin=margin / 100)
except (ValueError, KeyError, UnicodeError) as exc:
    st.error(str(exc))
    st.stop()
selected = actions.loc[actions.selected_under_budget].sort_values("expected_incremental_profit", ascending=False)
a, b, c, d = st.columns(4)
a.metric("Customers", len(actions))
b.metric("Selected", len(selected))
c.metric("Offer cost", f"{selected.action_cost.sum():,.2f}")
d.metric("Expected incremental profit", f"{selected.expected_incremental_profit.sum():,.2f}")
st.caption(f"{rejected} invalid or unidentified lines excluded across the input. Revenue features use positive purchases only.")
st.subheader("Scenario comparison")
st.caption("Only OptimizedBudget enforces the spending cap. Other scenarios show unconstrained comparisons.")
st.dataframe(summary, hide_index=True)
st.subheader("Lifecycle segments")
st.bar_chart(actions.RFM_SEGMENT.value_counts())
st.subheader("Prioritized actions")
cols = ["customer_id","RFM_SEGMENT","segment","recommended_action","action_cost","expected_incremental_profit"]
st.dataframe(selected[cols], hide_index=True)
st.download_button("Export actions as JSON", selected[cols].to_json(orient="records"), "actions.json", "application/json")
