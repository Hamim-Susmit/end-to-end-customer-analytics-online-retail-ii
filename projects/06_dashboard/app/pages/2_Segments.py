"""Segments page with KPI breakdowns."""
import sys
from pathlib import Path

import plotly.express as px
import streamlit as st

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from db import query_df
from filters import get_filters

st.title("Segments")
filters = get_filters()

segment_df = query_df("""
    SELECT segment, count(*) AS customers, sum(monetary_revenue) AS revenue,
           avg(monetary_revenue) AS avg_revenue_per_customer, avg(recency_days) AS avg_recency_days,
           avg(frequency_orders) AS avg_orders, avg(return_rate) AS avg_return_rate,
           avg(churn_prob) AS avg_churn_prob, avg(clv) AS avg_clv
    FROM vw_customer_master
    WHERE last_order_date BETWEEN :start_date AND :end_date
      AND (:country = 'All' OR country = :country)
    GROUP BY segment ORDER BY revenue DESC
""", filters)

if filters["segment"] != "All":
    segment_df = segment_df[segment_df["segment"] == filters["segment"]]

if segment_df.empty:
    st.warning("No segment data available for the current filters.")
else:
    revenue_fig = px.bar(
        segment_df,
        x="segment",
        y="revenue",
        title="Revenue by Segment",
        text_auto=True,
    )
    customers_fig = px.bar(
        segment_df,
        x="segment",
        y="customers",
        title="Customers by Segment",
        text_auto=True,
    )

    st.plotly_chart(revenue_fig, use_container_width=True)
    st.plotly_chart(customers_fig, use_container_width=True)

    st.dataframe(segment_df, use_container_width=True)
