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


def test_invalid_lines_and_margin():
    import pytest
    raw = sample()
    bad = raw.iloc[:4].copy()
    bad["unit_price"] = bad.unit_price.astype(float)
    bad["quantity"] = bad.quantity.astype(float)
    bad.loc[0, "invoice"] = " "
    bad.loc[1, "customer_id"] = " "
    bad.loc[2, "unit_price"] = float("inf")
    bad.loc[3, "quantity"] = float("-inf")
    _, actual, rejected = analyze(pd.concat([raw, bad], ignore_index=True), "2011-06-30", 25)
    _, expected, _ = analyze(raw, "2011-06-30", 25)
    assert rejected == 4
    pd.testing.assert_frame_equal(actual, expected, check_dtype=False)
    for value in (-0.1, 1.1, float("nan")):
        with pytest.raises(ValueError, match="Margin"):
            analyze(raw, "2011-06-30", 25, margin=value)


def test_margin_sensitivity():
    app = AppTest.from_file(Path(__file__).resolve().parents[1] / "decision_review.py", default_timeout=40).run()
    assert float(app.metric[3].value.replace(",", "")) > 0
    app.slider[0].set_value(0).run()
    assert not app.exception and not app.error
    assert [m.value for m in list(app.metric)[1:]] == ["0", "0.00", "0.00"]
