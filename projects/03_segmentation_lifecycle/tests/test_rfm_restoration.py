import pandas as pd
import pytest
from src.rfm import score_rfm


def test_constant_recency():
    df = pd.DataFrame({'recency_days': [10, 10, 10], 'frequency': [1, 2, 3], 'monetary': [10, 20, 30]})
    result = score_rfm(df)
    assert result['R'].tolist() == [3, 3, 3]
    assert result['RFM_SCORE'].str.len().eq(3).all()


def test_missing_input():
    df = pd.DataFrame({'recency_days': [None], 'frequency': [1], 'monetary': [10]})
    with pytest.raises(ValueError):
        score_rfm(df)
