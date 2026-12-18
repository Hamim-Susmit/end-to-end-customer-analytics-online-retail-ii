import pandas as pd
from src.simulation import optimize_under_budget, run_simulation_scenarios, SimulationConfig

def test_budget():
    df=pd.DataFrame({"expected_incremental_profit":[9,8,-1,2],"action_cost":[6,5,1,0]})
    selected,mask=optimize_under_budget(df,6)
    assert selected.index.tolist()==[0,3]
    assert selected.action_cost.sum()==6
    assert mask.tolist()==[True,False,False,True]

def test_scenario():
    df=pd.DataFrame({"customer_id":[1,2],"frequency_orders":[2,2],"purchase_span_months":[1,1],"avg_order_value":[1000,1000],"recommended_action":["FreeShipping","FreeShipping"],"segment":["Save","Save"]})
    summary, enriched=run_simulation_scenarios(df,SimulationConfig(budget=5))
    row=summary.set_index("scenario_name").loc["OptimizedBudget"]
    assert row.total_cost==5 and row.customers_targeted==1
    assert row.net_profit==row.expected_profit_saved-row.total_cost
