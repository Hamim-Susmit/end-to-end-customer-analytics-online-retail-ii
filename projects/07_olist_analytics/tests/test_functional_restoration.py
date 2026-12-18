import os
from pathlib import Path
import psycopg2
import sqlparse
from decimal import Decimal

def test_revenue_queries():
    with psycopg2.connect(os.environ["TEST_DB_URL"]) as conn:
        with conn.cursor() as c:
            c.execute(Path("sql/01_schema_design.sql").read_text())
            c.execute("""INSERT INTO customers(customer_id,customer_unique_id) VALUES ('c','u');
            INSERT INTO products(product_id) VALUES ('p');
            INSERT INTO sellers(seller_id) VALUES ('s');
            INSERT INTO orders(order_id,customer_id,order_status,order_purchase_timestamp) VALUES ('a','c','delivered','2024-01-01'),('b','c','delivered','2024-01-02'),('x','c','canceled','2024-01-02');
            INSERT INTO order_items(order_id,order_item_id,product_id,seller_id,price,freight_value) VALUES ('a',1,'p','s',10,0),('a',2,'p','s',20,0),('b',1,'p','s',30,0),('x',1,'p','s',999,0);""")
            queries=sqlparse.split(Path("sql/03_revenue_analytics.sql").read_text())
            c.execute(queries[0])
            row=c.fetchone()
            assert row[0]==2 and row[4]==Decimal("60") and row[5]==Decimal("30")
            for q in queries[1:]:
                if sqlparse.parse(q)[0].get_type()=="SELECT":
                    c.execute(q)
                    c.fetchall()
        conn.rollback()
