import pandas as pd
from src.simulation import optimize_under_budget

def test_exclude_zero_cost():
    df = pd.DataFrame({'action_cost': [0, 1], 'expected_incremental_profit': [2, 1]})
    selected, mask = optimize_under_budget(df, 1, allow_zero_cost=False)
    assert selected.index.tolist() == [1]
