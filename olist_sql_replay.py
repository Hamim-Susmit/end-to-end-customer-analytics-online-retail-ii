"""Replay Olist through an isolated PostgreSQL schema and reconcile with pandas."""
import argparse
import json
from io import StringIO
from pathlib import Path
import psycopg2
from psycopg2 import sql
import sqlparse
from olist_analytics import read_dataset, analyze

SQL = Path(__file__).resolve().parent / "projects/07_olist_analytics/sql"
# Source names differ slightly from database names. Load analytical fields only.
TABLES = [
    ("customers", "customers", {"customer_id":"customer_id","customer_unique_id":"customer_unique_id","customer_zip_code_prefix":"customer_zip_code","customer_city":"customer_city","customer_state":"customer_state"}),
    ("products", "products", {"product_id":"product_id","product_category_name":"product_category","product_name_lenght":"product_name_length","product_description_lenght":"product_description_length","product_photos_qty":"product_photos_qty","product_weight_g":"product_weight_g","product_length_cm":"product_length_cm","product_height_cm":"product_height_cm","product_width_cm":"product_width_cm"}),
    ("sellers","sellers",{"seller_id":"seller_id","seller_zip_code_prefix":"seller_zip_code","seller_city":"seller_city","seller_state":"seller_state"}),
    ("orders","orders",{x:x for x in ("order_id","customer_id","order_status","order_purchase_timestamp","order_approved_at","order_delivered_carrier_date","order_delivered_customer_date","order_estimated_delivery_date")}),
    ("order_items","order_items",{x:x for x in ("order_id","order_item_id","product_id","seller_id","shipping_limit_date","price","freight_value")}),
    ("order_payments","order_payments",{x:x for x in ("order_id","payment_sequential","payment_type","payment_installments","payment_value")}),
    ("order_reviews","order_reviews",{x:x for x in ("review_id","order_id","review_score","review_creation_date","review_answer_timestamp")}),
    ("translation","product_category_translation",{"product_category_name":"category_name_portuguese","product_category_name_english":"category_name_english"}),
]

def replay(path, dsn):
    if psycopg2.extensions.parse_dsn(dsn).get("host") not in ("localhost","127.0.0.1"):
        raise ValueError("Only disposable local PostgreSQL is supported")
    frames, hashes = read_dataset(path)
    metrics,_=analyze(frames)
    with psycopg2.connect(dsn) as conn, conn.cursor() as cur:
        cur.execute("CREATE SCHEMA olist_replay")
        cur.execute("SET LOCAL search_path TO olist_replay")
        cur.execute((SQL/"01_schema_design.sql").read_text())
        for key, table, mapping in TABLES:
            frame=frames[key][list(mapping)].rename(columns=mapping)
            # Nullable integer product measurements arrive as float due to blank values.
            if key=="products":
                for c in frame.columns.difference(["product_id","product_category"]):
                    frame[c]=frame[c].astype("Int64")
            buffer=StringIO()
            frame.to_csv(buffer,index=False,header=False,na_rep="\\N")
            buffer.seek(0)
            query=sql.SQL("COPY {} ({}) FROM STDIN WITH (FORMAT CSV, NULL '\\N')").format(sql.Identifier(table),sql.SQL(",").join(map(sql.Identifier,frame.columns)))
            cur.copy_expert(query.as_string(cur),buffer)
            cur.execute(sql.SQL("SELECT count(*) FROM {}").format(sql.Identifier(table)))
            assert cur.fetchone()[0]==len(frame), table
        cur.execute("SELECT count(*), count(distinct order_id), count(distinct customer_unique_id), sum(total_order_value) FROM vw_order_analytics")
        n,orders,buyers,total=cur.fetchone()
        assert n==metrics["delivered_item_rows"] and orders==metrics["delivered_orders_with_items"] and buyers==metrics["unique_buyers"]
        assert abs(float(total)-metrics["order_value_brl"])<0.01
        # Original revenue queries, including the corrected customer grain.
        queries=sqlparse.split((SQL/"03_revenue_analytics.sql").read_text())
        cur.execute(queries[0])
        row=cur.fetchone()
        assert row[0]==orders and row[1]==buyers and abs(float(row[4])-float(total))<0.01
        assert abs(float(row[5])-metrics["average_order_value_brl"])<0.01
        for q in queries[1:]:
            if sqlparse.parse(q)[0].get_type()=="SELECT":
                cur.execute(q)
                cur.fetchall()
        conn.rollback()
    return {"source_sha256": hashes, "rows":{k:len(v) for k,v in frames.items()},
            "metrics":metrics, "postgres_reconciled":True}

if __name__=="__main__":
    import os
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source")
    p.add_argument("--output",default="olist-evidence.json")
    a=p.parse_args()
    result=replay(a.source,os.environ["OLIST_DB_URL"])
    print(json.dumps(result,indent=2,allow_nan=False))
    Path(a.output).write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
