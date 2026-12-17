import os
from pathlib import Path
import psycopg2
from streamlit.testing.v1 import AppTest
from decimal import Decimal

def test_views_and_overview():
    root=Path(__file__).resolve().parents[1]
    with psycopg2.connect(os.environ["TEST_DB_URL"]) as conn:
        with conn.cursor() as c:
            c.execute("CREATE TABLE fact_orders(invoice_no text, invoice_date timestamp, customer_id text, country text, stock_code text, description text, quantity integer, unit_price numeric)")
            c.execute("""INSERT INTO fact_orders VALUES ('a','2020-01-01','1','UK','x','x',1,10),('b','2020-01-01','1','UK','x','x',1,20),('c','2020-01-01','2','FR','x','x',1,30)""")
            for p in sorted((root/"sql").glob("*.sql")):
                c.execute(p.read_text())
            c.execute("SELECT active_customers,orders,revenue,repeat_rate FROM vw_monthly_metrics")
            assert c.fetchone()==(2,3,60,Decimal("0.5"))
            c.execute("INSERT INTO customer_predictions VALUES ('1',0.8,200),('2',0.3,100)")
            c.execute("SELECT MAX(recency_days) FROM vw_customer_master")
            assert c.fetchone()[0] == 0
    app=AppTest.from_file(root/"app/Home.py",default_timeout=30).run()
    app.switch_page("pages/1_Overview.py").run()
    assert not app.exception
    assert any(m.label=="Total Orders" and m.value=="3" for m in app.metric)
    app.selectbox[0].select('UK').run()
    assert not app.exception
    assert any(m.label=="Total Orders" and m.value=="2" for m in app.metric)
    for page in ['2_Segments', '3_Risk_Value', '4_Customer_Drilldown']:
        app.switch_page("pages/" + page + ".py").run()
        assert not app.exception
        app.selectbox[0].select('UK').run()
        assert not app.exception
        assert len(app.dataframe[0].value) == 1
    app.text_input[0].set_value("1").run()
    assert not app.exception
    assert any(m.label == 'Orders' and m.value == '2' for m in app.metric)
    app.text_input[0].set_value("2").run()
    assert not app.exception
    assert not any(m.label == 'Orders' for m in app.metric)
