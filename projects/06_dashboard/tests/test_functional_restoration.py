from pathlib import Path
from streamlit.testing.v1 import AppTest

def test_home():
    app=AppTest.from_file(Path(__file__).resolve().parents[1] / "app" / "Home.py", default_timeout=15).run()
    assert not app.exception
    assert app.title[0].value=="Customer Intelligence Decision System"
