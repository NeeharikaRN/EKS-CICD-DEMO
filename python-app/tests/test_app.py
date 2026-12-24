import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import app  # noqa: E402


def test_home_returns_app_name():
    res = app.test_client().get("/")
    assert res.status_code == 200
    assert res.get_json()["app"] == "python-demo"


def test_health():
    res = app.test_client().get("/health")
    assert res.status_code == 200
    assert res.data == b"ok"
