"""Trains a new version of the model. The name, the first day and the last one:

    python train.py v2 2026-03-01 2027-04-30

It does not change the service: for that, write the name of the new version in settings.json."""
import sys

import joblib
import numpy as np
from sklearn.linear_model import RidgeCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from energy import HERE, TARGET, features, read_data


def train(days, first, last):
    """A linear model, with the days between the two dates."""
    X, y = features(days).loc[first:last], days.loc[first:last, TARGET]
    complete = X.notna().all(axis=1) & y.notna()
    model = make_pipeline(StandardScaler(), RidgeCV(np.logspace(-1, 3, 9))).fit(X[complete], y[complete])
    return {"model": model, "columns": list(X.columns), "first": first, "last": last, "days": int(complete.sum())}


if __name__ == "__main__":
    version, first, last = sys.argv[1:]
    saved = train(read_data(), first, last)
    joblib.dump(saved, HERE / "models" / f"{version}_{TARGET}.joblib")
    print(f"models/{version}_{TARGET}.joblib: trained with {saved['days']} days, from {first} to {last}")
