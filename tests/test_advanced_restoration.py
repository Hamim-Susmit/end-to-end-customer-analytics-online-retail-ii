import os
from pathlib import Path
import psycopg2
import sqlparse
from decimal import Decimal

def test_sql():
    root=Path("projects/02_sql_analytics/sql")
    with psycopg2.connect(os.environ["TEST_DB_URL"]) as conn:
        with conn.cursor() as c:
            c.execute("CREATE TABLE retail_transactions(invoice text, invoice_date timestamp, customer_id text, stock_code text, description text, quantity integer, unit_price numeric, country text)")
            c.execute("""INSERT INTO retail_transactions VALUES ('a','2020-01-01','1','x','x',1,10,'UK'),('b','2020-01-02','1','x','x',1,20,'UK'),('c','2020-01-03','2','x','x',1,30,'UK'),('C4','2020-01-03','2','x','x',1,999,'UK')""")
            c.execute((root/"00_setup.sql").read_text())
            for q in sqlparse.split((root/"01_monthly_active_customers.sql").read_text()):
                c.execute(q)
            row=c.fetchone()
            assert row[1:6]==(2,60,3,20,Decimal("1.5"))
        conn.rollback()
