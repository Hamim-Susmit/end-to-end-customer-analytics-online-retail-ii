import pandas as pd
import numpy as np
from src.features import build_customer_features, build_time_based_labels
from src.modeling import select_feature_columns, build_churn_models, build_value_models

def test_cutoff():
    df=pd.DataFrame(dict(CustomerID=[1,1,2],InvoiceNo=["a","b","c"],InvoiceDate=pd.to_datetime(["2020-01-01","2020-02-01","2020-01-01"]),line_revenue=[10,999,20],is_cancellation=False,is_return_line=False,StockCode="x",Description="x",Country="UK",Quantity=1))
    cutoff=pd.Timestamp("2020-01-15")
    f=build_customer_features(df,cutoff)
    assert f.total_revenue.tolist()==[10,20]
    assert build_time_based_labels(df,cutoff,pd.Timestamp("2020-03-01")).to_dict()=={1:0,2:1}

def test_models():
    x=pd.DataFrame({"recency_days":range(20),"country_mode":["UK"]*20,"churned_90d":[0]*10+[1]*10,"future_revenue_90d":range(20),"train_flag":True})
    n,c=select_feature_columns(x)
    assert n==["recency_days"]
    y=x.churned_90d
    for model in build_churn_models(n,c).values():
        model.fit(x[n+c],y)
        p=model.predict_proba(x[n+c])
        assert np.isfinite(p).all() and np.allclose(p.sum(axis=1),1)
    for model in build_value_models(n,c).values():
        model.fit(x[n+c],x.future_revenue_90d)
        assert np.isfinite(model.predict(x[n+c])).all()
