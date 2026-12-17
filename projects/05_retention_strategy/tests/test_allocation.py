import pandas as pd
import pytest
from src.simulation import optimize_under_budget


def test_combination_beats_largest_single_offer():
    data = pd.DataFrame({"expected_incremental_profit":[9, 8, 7, 1], "action_cost":[6, 5, 5, 0]}, index=[1,1,2,3])
    rows, mask = optimize_under_budget(data, 10, allow_zero_cost=False)
    assert mask.tolist() == [False, True, True, False]
    assert rows.expected_incremental_profit.sum() == 15
    assert rows.action_cost.sum() == 10
    assert optimize_under_budget(data, 0)[0].expected_incremental_profit.sum() == 1
    with pytest.raises(ValueError):
        optimize_under_budget(data, -1)
