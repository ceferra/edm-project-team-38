"""What the daily run, the training, the tests and the web page have in common."""
import datetime as dt
import json
import os
import time
from pathlib import Path
from zoneinfo import ZoneInfo

import joblib
import pandas as pd

HERE = Path(__file__).parent
SETTINGS = json.loads((HERE / "settings.json").read_text())
TARGET, VERSION = SETTINGS["target"], SETTINGS["model"]
TARGETS = {"renewable": ("Renewable part of the electricity", "%"), "wind": ("Electricity from the wind", "GWh"),
           "solar": ("Electricity from the sun", "GWh"), "hydro": ("Electricity from water", "GWh"),
           "gas": ("Electricity from gas", "GWh"), "demand": ("Electricity that is needed", "GWh"),
           "co2": ("CO2 for each MWh of electricity", "kg")}
NAME, UNIT = TARGETS[TARGET]


def now():
    """The date and the time in Spain: the computers of GitHub and Render live in another time zone.
    TODAY=2027-05-06 makes the program believe that it is another day."""
    if "TODAY" in os.environ:
        return dt.datetime.fromisoformat(os.environ["TODAY"] + "T12:00")
    return dt.datetime.now(ZoneInfo("Europe/Madrid")).replace(tzinfo=None, microsecond=0)


COPIES = {}


def read(address):
    """A table with one row for each day. It is kept for ten minutes; if the address does not answer, we use the last copy."""
    moment, table = COPIES.get(address, (0, None))
    if time.time() - moment > 600:
        try:
            table = pd.read_csv(address, index_col="date", parse_dates=True)
            COPIES[address] = (time.time(), table)
        except OSError:
            if table is None:
                raise
    return table.copy()


def read_data():
    """The file of the course. The last row is tomorrow; today and tomorrow have weather, but no electricity yet."""
    return read(os.environ.get("DATA", SETTINGS["data"]))


def read_predictions():
    """The predictions of the daily run. The page reads them from GitHub: its own copy is as old as the last deployment."""
    repository = os.environ.get("RENDER_GIT_REPO_SLUG")            # Render tells the service which repository is yours
    return read(f"https://raw.githubusercontent.com/{repository}/main/predictions.csv" if repository else HERE / "predictions.csv")


def features(days):
    """What the model knows of each day: the weather forecast, the last values and whether it is the weekend."""
    X = days[[c for c in days if c.startswith(("wind_", "sun_", "temp_"))]].copy()
    known = days[TARGET].ffill()
    X["last"] = known.shift(2)                                     # the day before, we only know the day before that
    X["week"] = known.shift(2).rolling(7).mean()
    X["weekend"] = (X.index.dayofweek >= 5).astype(float)
    return X


def predict(days, version=VERSION):
    """The prediction of one version of the model for each day of the table."""
    saved = joblib.load(HERE / "models" / f"{version}_{TARGET}.joblib")
    X = features(days)[saved["columns"]].dropna()
    return pd.Series(saved["model"].predict(X), index=X.index)
