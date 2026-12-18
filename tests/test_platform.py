import io
from pathlib import Path
import pandas as pd
import pytest
from retail_ops import operations, excel_report
from olist_analytics import analyze, sample

def test_inventory():
    raw=pd.DataFrame({"invoice":["A","B","C1","D"],"invoice_date":["2010-01-01","2011-01-01","2011-01-01","bad"],
        "customer_id":["1","2","1","2"],"stock_code":["X","Y","X","X"],"description":["Tea","Coffee","Tea","Tea"],
        "quantity":[2,1,-1,9],"unit_price":[10,4,10,99],"country":["UK","FR","UK","UK"]})
    m,t=operations(raw)
    assert m["gross_revenue"]==24 and m["net_revenue"]==14 and m["weighted_selling_price"]==8
    assert m["purchase_orders"]==2 and m["excluded_lines"]==1
    assert t["low_sales_products"].stock_code.tolist()==["Y","X"]
    assert operations(raw,["UK"])[0]["paid_units"]==2
    book=pd.ExcelFile(io.BytesIO(excel_report(m,t)))
    assert set(book.sheet_names)=={"KPIs",*t.keys()}
    assert pd.read_excel(book,"KPIs").gross_revenue.iloc[0]==24

def test_olist_no_join_fanout_and_repeat_buyers():
    m,t=analyze(sample())
    assert m["delivered_orders_with_items"]==2 and m["unique_buyers"]==1
    assert m["repeat_buyer_rate"]==1 and m["order_value_brl"]==70 and m["average_order_value_brl"]==35
    assert m["reported_payments_brl"]==70 and t["monthly"].order_value_brl.sum()==70
    assert t["cohorts"].retention_rate.tolist()==[1,1]

def test_invalid_olist_relationship():
    frames=sample()
    frames["order_items"].loc[0,"product_id"]="unmatched"
    with pytest.raises(ValueError, match="Unmatched"):
        analyze(frames)

def test_dashboard_pages():
    from streamlit.testing.v1 import AppTest
    root = Path(__file__).resolve().parents[1]
    for path,title in [("platform_pages/operations.py","UK retail operations"),("platform_pages/olist.py","Brazilian Olist analytics")]:
        app=AppTest.from_file(root / path,default_timeout=30).run()
        assert not app.exception
        assert app.title[0].value==title
    app=AppTest.from_file(root / "retail_platform.py",default_timeout=30).run()
    assert not app.exception
