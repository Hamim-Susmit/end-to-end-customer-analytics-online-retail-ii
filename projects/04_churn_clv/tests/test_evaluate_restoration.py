import numpy as np
from src.evaluate import regression_metrics

def test_rmse():
    assert regression_metrics(np.array([1,3]), np.array([2,4]))['rmse'] == 1.0
