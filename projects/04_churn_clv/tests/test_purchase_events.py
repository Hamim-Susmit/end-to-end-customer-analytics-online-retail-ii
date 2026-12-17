import pandas as pd
from src.features import build_customer_features


def test_order_cadence_and_signed_quantity():
    df = pd.DataFrame({'CustomerID':[1]*5, 'InvoiceNo':['A','A','B','C1','D'],
        'InvoiceDate':pd.to_datetime(['2010-01-01','2010-01-01','2010-01-11','2010-01-12','2010-02-15']),
        'Quantity':[1,2,1,-1,100], 'line_revenue':[2,4,2,-2,200],
        'is_cancellation':[False,False,False,True,False], 'is_return_line':[False,False,False,True,False],
        'StockCode':['a','b','a','a','a'], 'Description':['Tea']*5, 'Country':['UK']*5})
    row = build_customer_features(df, pd.Timestamp('2010-01-15')).iloc[0]
    assert row.avg_days_between_purchases == 10
    assert row.net_quantity == 3
    assert row.num_invoices == 2
    assert row.total_revenue == 8
