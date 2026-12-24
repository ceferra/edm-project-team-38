"""The daily run: makes the prediction for tomorrow and saves it in predictions.csv.
GitHub runs it every day (.github/workflows/daily.yml). In your computer: python daily.py"""
import pandas as pd

from energy import HERE, NAME, UNIT, VERSION, now, predict, read_data

FILE = HERE / "predictions.csv"

days = read_data()
tomorrow = days.index[-1]
value = round(float(predict(days)[tomorrow]), 1)

saved = pd.read_csv(FILE, index_col="date", dtype=object)
saved.loc[f"{tomorrow:%Y-%m-%d}"] = [value, VERSION, f"{now():%Y-%m-%d %H:%M}"]
saved.sort_index().to_csv(FILE)
print(f"{NAME}, {tomorrow:%A %d %B %Y}: {value} {UNIT} ({VERSION})")
