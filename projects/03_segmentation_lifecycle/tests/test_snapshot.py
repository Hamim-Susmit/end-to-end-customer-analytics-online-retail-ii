import pandas as pd
from src.features import make_customer_table
from src.io import load_raw_transactions


def test_snapshot(tmp_path):
    path = tmp_path / 'sales.xlsx'
    row = pd.DataFrame({'Invoice':[1], 'InvoiceDate':[pd.Timestamp('2010-01-01')], 'Customer ID':[5], 'Price':[10], 'Quantity':[1]})
    with pd.ExcelWriter(path) as writer:
        row.to_excel(writer, sheet_name='old', index=False)
        row.assign(Invoice=2, InvoiceDate=pd.Timestamp('2011-01-01')).to_excel(writer, sheet_name='new', index=False)
    data = load_raw_transactions(path)
    assert len(data) == 2
    data['Revenue'] = data.UnitPrice * data.Quantity
    result = make_customer_table(data, pd.Timestamp('2010-01-10'))
    assert result.iloc[0].monetary == 10
    assert result.iloc[0].recency_days == 9
