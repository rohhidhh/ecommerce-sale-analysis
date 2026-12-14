from pathlib import Path

import pytest

from olist import config

REPO = Path(__file__).resolve().parents[1]


def test_dashboard_script_runs_without_errors():
    if not config.PROCESSED_DIR.exists():
        pytest.skip("Run `python run_all.py` first")
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file(str(REPO / "app.py"), default_timeout=120)
    app.run()
    assert not app.exception, app.exception
