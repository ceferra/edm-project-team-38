"""What has to be true before a change goes out. GitHub runs it after each push, and Render waits for it: pytest
These tests do not need the Internet: they use tests/days.csv, a piece of the file of the course on a good day."""
import os
import sys
from pathlib import Path

HERE = Path(__file__).parent
os.environ["DATA"] = str(HERE / "days.csv")
sys.path.insert(0, str(HERE.parent))

from fastapi.testclient import TestClient

import energy
from app import app

web = TestClient(app)


def test_the_model_in_service_gives_a_reasonable_number():
    days = energy.read_data()
    known = days[energy.TARGET].dropna()
    assert known.min() * 0.5 < energy.predict(days).iloc[-1] < known.max() * 1.5


def test_the_service_says_which_model_it_has():
    answer = web.get("/health")
    assert answer.status_code == 200
    assert answer.json()["model"] == energy.VERSION


def test_nonsense_gets_an_error_and_not_a_number():
    assert web.get("/prediction", params={"day": "yesterday"}).status_code == 422
    assert web.get("/what-if", params={"wind": -1}).status_code == 422


# Your turn. What should happen when a column of the file is missing? And when the file is three days old?
