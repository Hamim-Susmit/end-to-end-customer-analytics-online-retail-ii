"""Unified local dashboard. Run: streamlit run retail_platform.py."""
import streamlit as st

st.set_page_config(page_title="Retail Intelligence Platform", layout="wide")
st.navigation([
    st.Page("platform_pages/operations.py", title="UK retail operations", default=True),
    st.Page("decision_review.py", title="UK retention decision review"),
    st.Page("platform_pages/olist.py", title="Brazilian Olist analytics"),
]).run()
