import pandas as pd
from replay import snapshot, cleaning, TEST, WINDOW


def test_boundaries():
    data = pd.DataFrame({
        "CustomerID": ["a", "b", "a", "b", "new"],
        "InvoiceNo": list("12345"),
        "InvoiceDate": [TEST - WINDOW, TEST - WINDOW, TEST, TEST + WINDOW, TEST],
        "UnitPrice": [1, 2, 3, 4, 5], "Quantity": 1, "Country": "UK",
        "Description": "tea", "StockCode": "X",
    })
    data = cleaning.clean_transactions(data)
    x, y, v = snapshot(data, TEST)
    assert x.index.tolist() == ["a", "b"]
    assert y.tolist() == [0, 1] and v.tolist() == [3, 0]
    pd.testing.assert_frame_equal(x, snapshot(data.iloc[:2], TEST)[0])
