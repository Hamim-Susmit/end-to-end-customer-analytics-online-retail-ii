"""Olist analytics at order/item grain (BRL), isolated from UK retail."""
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
import hashlib
import json
import numpy as np
import pandas as pd

SOURCE = "https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce"
FILES = {name: f"olist_{name}_dataset.csv" for name in
         ("customers", "orders", "order_items", "products", "sellers", "order_payments", "order_reviews")}
FILES["translation"] = "product_category_name_translation.csv"
KEYS = {"customers": ["customer_id"], "orders": ["order_id"], "order_items": ["order_id", "order_item_id"],
        "products": ["product_id"], "sellers": ["seller_id"], "order_payments": ["order_id", "payment_sequential"],
        "translation": ["product_category_name"]}

def read_dataset(path):
    """Load CSV bundle without extracting untrusted archive paths; capture hashes."""
    path = Path(path)
    frames, hashes = {}, {}
    def load(key, content):
        hashes[FILES[key]] = hashlib.sha256(content).hexdigest()
        frames[key] = pd.read_csv(BytesIO(content), dtype={"customer_zip_code_prefix": "string", "seller_zip_code_prefix": "string"})
    if path.is_dir():
        for key, name in FILES.items():
            load(key, (path / name).read_bytes())
    else:
        with ZipFile(path) as archive:
            for key, name in FILES.items():
                matching = [p for p in archive.namelist() if Path(p).name == name]
                if len(matching) != 1:
                    raise ValueError(f"Expected one {name}")
                load(key, archive.read(matching[0]))
    return frames, hashes

def checked(frames):
    for name, cols in KEYS.items():
        frame = frames[name]
        if frame[cols].isna().any().any() or frame.duplicated(cols).any():
            raise ValueError(f"Invalid primary key in {name}")
    for fact, key, dim in [("orders", "customer_id", "customers"), ("order_items", "order_id", "orders"),
                           ("order_items", "product_id", "products"), ("order_items", "seller_id", "sellers"),
                           ("order_payments", "order_id", "orders"), ("order_reviews", "order_id", "orders")]:
        if not frames[fact][key].isin(frames[dim][key]).all():
            raise ValueError(f"Unmatched {fact}.{key}")
    for table, cols in [("order_items", ["price", "freight_value"]), ("order_payments", ["payment_value"])]:
        for col in cols:
            values = pd.to_numeric(frames[table][col], errors="coerce")
            if values.isna().any() or not np.isfinite(values).all() or (values < 0).any():
                raise ValueError(f"Invalid monetary value: {table}.{col}")
    return frames

def analyze(frames):
    checked(frames)
    orders = frames["orders"].merge(frames["customers"][["customer_id", "customer_unique_id", "customer_state"]],
                                    on="customer_id", validate="many_to_one")
    orders["month"] = pd.to_datetime(orders.order_purchase_timestamp, errors="raise").dt.to_period("M").astype(str)
    delivered = orders[orders.order_status.eq("delivered")].copy()
    lines = frames["order_items"].merge(delivered[["order_id", "customer_unique_id", "customer_state", "month"]],
                                        on="order_id", validate="many_to_one")
    lines["merchandise_brl"] = pd.to_numeric(lines.price)
    lines["freight_brl"] = pd.to_numeric(lines.freight_value)
    lines["order_value_brl"] = lines.merchandise_brl + lines.freight_brl
    delivered_ids = set(lines.order_id)
    buyers = lines.groupby("customer_unique_id").order_id.nunique()
    count = len(delivered_ids)
    total = float(lines.order_value_brl.sum())
    payments = frames["order_payments"]
    metrics = {"source_orders": len(orders), "delivered_orders_with_items": count, "delivered_item_rows": len(lines),
        "unique_buyers": len(buyers), "repeat_buyer_rate": float((buyers > 1).mean()) if len(buyers) else 0.0,
        "merchandise_brl": float(lines.merchandise_brl.sum()), "freight_brl": float(lines.freight_brl.sum()),
        "order_value_brl": total, "average_order_value_brl": total / count if count else None,
        "reported_payments_brl": float(payments.loc[payments.order_id.isin(delivered_ids), "payment_value"].sum())}
    monthly = lines.groupby("month").agg(order_value_brl=("order_value_brl", "sum"), orders=("order_id", "nunique"),
                                          buyers=("customer_unique_id", "nunique")).reset_index()
    products = frames["products"][["product_id", "product_category_name"]]
    categories = lines.merge(products, on="product_id", validate="many_to_one").merge(frames["translation"], on="product_category_name", how="left", validate="many_to_one")
    categories["category"] = categories.product_category_name_english.fillna(categories.product_category_name).fillna("Unknown")
    category = categories.groupby("category").agg(merchandise_brl=("merchandise_brl","sum"), orders=("order_id","nunique")).reset_index()
    states = lines.groupby("customer_state").agg(order_value_brl=("order_value_brl","sum"), buyers=("customer_unique_id","nunique")).reset_index()
    activity = lines[["customer_unique_id", "month"]].drop_duplicates()
    activity["cohort"] = activity.groupby("customer_unique_id").month.transform("min")
    cohort = activity.groupby(["cohort", "month"]).size().rename("active_buyers").reset_index()
    cohort["cohort_size"] = cohort.groupby("cohort").active_buyers.transform("first")
    cohort["retention_rate"] = cohort.active_buyers / cohort.cohort_size
    return metrics, {"monthly": monthly, "categories": category, "states": states, "cohorts": cohort}

def sample():
    return {"customers": pd.DataFrame({"customer_id":["c1","c2","c3"], "customer_unique_id":["u1","u1","u2"],"customer_state":["SP","SP","RJ"]}),
      "orders":pd.DataFrame({"order_id":["o1","o2","o3"],"customer_id":["c1","c2","c3"],"order_status":["delivered","delivered","canceled"],"order_purchase_timestamp":["2017-01-01","2017-02-01","2017-02-01"]}),
      "order_items":pd.DataFrame({"order_id":["o1","o1","o2","o3"],"order_item_id":[1,2,1,1],"product_id":["p","p","p","p"],"seller_id":["s"]*4,"price":[10,20,30,999],"freight_value":[2,3,5,0]}),
      "products":pd.DataFrame({"product_id":["p"],"product_category_name":["cat"]}),
      "sellers":pd.DataFrame({"seller_id":["s"]}),
      "order_payments":pd.DataFrame({"order_id":["o1","o1","o2","o3"],"payment_sequential":[1,2,1,1],"payment_value":[15,20,35,999]}),
      "order_reviews":pd.DataFrame({"order_id":["o1","o1"],"review_id":["r1","r2"]}),
      "translation":pd.DataFrame({"product_category_name":["cat"],"product_category_name_english":["Category"]})}

def main():
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", help="Olist ZIP or CSV folder")
    parser.add_argument("--output", default="olist-evidence.json")
    args=parser.parse_args()
    frames, hashes=read_dataset(args.source)
    metrics,tables=analyze(frames)
    print(json.dumps(metrics, indent=2))
    result={"dataset":SOURCE,"sha256":hashes,"rows":{k:len(v) for k,v in frames.items()},"metrics":metrics}
    Path(args.output).write_text(json.dumps(result, indent=2, allow_nan=False)+"\n")

if __name__=="__main__":
    main()
