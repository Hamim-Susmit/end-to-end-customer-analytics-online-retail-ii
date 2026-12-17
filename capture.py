"""Verify the live Streamlit deployment using headless Chromium."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={"width": 1440, "height": 1050})
    page.set_default_timeout(120000)
    page.goto("http://127.0.0.1:8501/Overview")
    metrics = json.loads(Path("evidence/metrics.json").read_text())
    expect(page.get_by_text("Total Orders", exact=True)).to_be_visible(timeout=120000)
    charts = page.locator(".js-plotly-plot")
    expect(charts).to_have_count(2, timeout=60000)
    values = page.locator('[data-testid="stMetricValue"]').all_inner_texts()
    print("Live overview", values, flush=True)
    assert int(values[1].replace(",", "")) == metrics["orders"]
    assert values[0] == f"£{metrics['revenue']:,.2f}"
    page.screenshot(path="evidence/overview.png", full_page=True)
    charts.last.scroll_into_view_if_needed()
    expect(charts.last.locator("path.js-line").first).to_be_visible(timeout=30000)
    charts.last.screenshot(path="evidence/activity.png")
    browser.close()
