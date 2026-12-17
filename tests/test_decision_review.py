from pathlib import Path
import pandas as pd
from streamlit.testing.v1 import AppTest
from retail_demo import sample, analyze, loader


def test_replay(tmp_path):
    raw = sample()
    path = tmp_path / "transactions.csv"
    raw.to_csv(path, index=False)
    data = loader.load_dataframe(str(path))
    _, before, _ = analyze(data, '2011-06-30', 25)
    _, after, _ = analyze(data[data.invoice_date < '2011-07-01'], '2011-06-30', 25)
    pd.testing.assert_frame_equal(before, after)
    selected = before.loc[before.selected_under_budget]
    assert len(before) == 40 and not selected.empty
    assert selected.action_cost.sum() <= 25
    assert (selected.expected_incremental_profit > 0).all()


def test_dashboard_budget():
    app = AppTest.from_file(Path(__file__).resolve().parents[1]/'decision_review.py', default_timeout=40).run()
    assert not app.exception and app.metric[0].value == '40'
    assert int(app.metric[1].value) > 0
    app.number_input[0].set_value(0.0).run()
    assert not app.exception and app.metric[1].value == '0'
