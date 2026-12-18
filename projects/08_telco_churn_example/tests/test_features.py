import pandas as pd
import pytest
from src.features import split_features


def test_exclude_identity_and_parse_blank_charges():
    data = pd.DataFrame({'customerID':['abc','xyz'], 'TotalCharges':['12.5',' '], 'Churn':['Yes','No']})
    x, y = split_features(data)
    assert list(x.columns) == ['TotalCharges']
    assert x.iloc[0,0] == 12.5 and pd.isna(x.iloc[1,0])
    assert y.tolist() == [1,0]
    with pytest.raises(ValueError):
        split_features(data.assign(Churn=[0, 0.5]))
