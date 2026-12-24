"""The service: an API for other programs and a page for people.
In your computer: uvicorn app:app --reload   and open http://127.0.0.1:8000 (the API explains itself in /docs)"""
import datetime as dt
import os

import matplotlib.pyplot as plt
from fastapi import FastAPI, HTTPException, Query
from shiny import App, render, ui

from energy import NAME, TARGET, UNIT, VERSION, predict, read_data, read_predictions

app = FastAPI(title=NAME)


@app.get("/health")
def health():
    """Is it alive, and which version is it? The page of the course asks this every evening."""
    return {"status": "ok", "target": TARGET, "model": VERSION, "commit": os.environ.get("RENDER_GIT_COMMIT", "")[:7]}


@app.get("/prediction")
def prediction(day: dt.date | None = None):
    """The prediction for one day, or the last one if you do not say which."""
    saved = read_predictions()
    if day:
        saved = saved[saved.index == str(day)]
    if saved.empty:
        raise HTTPException(404, "There is no prediction for that day")
    row = saved.iloc[-1]
    return {"day": f"{row.name:%Y-%m-%d}", "value": row["value"], "unit": UNIT, "model": row["model"], "made_at": row["made_at"]}


@app.get("/what-if")
def what_if(wind: float = Query(1, ge=0, le=3), sun: float = Query(1, ge=0, le=3), warmer: float = Query(0, ge=-15, le=15)):
    """What the model says if tomorrow has, for instance, half the wind (0.5), twice the sun (2) or five degrees more (5)."""
    days = read_data()
    tomorrow = days.index[-1]
    for start, change in (("wind_", lambda x: x * wind), ("sun_", lambda x: x * sun), ("temp_", lambda x: x + warmer)):
        columns = [c for c in days if c.startswith(start)]
        days.loc[tomorrow, columns] = change(days.loc[tomorrow, columns])
    return {"day": f"{tomorrow:%Y-%m-%d}", "value": round(float(predict(days)[tomorrow]), 1), "unit": UNIT, "model": VERSION}


page = ui.page_fluid(
    ui.h1(NAME),
    ui.output_ui("tomorrow"),
    ui.output_plot("chart", height="320px"),
    ui.h2("What if…?"),
    ui.input_slider("wind", "Wind (1 is what the forecast says)", 0, 3, 1, step=0.1),
    ui.input_slider("sun", "Sun (1 is what the forecast says)", 0, 3, 1, step=0.1),
    ui.input_slider("warmer", "Degrees more, or fewer", -15, 15, 0),
    ui.output_ui("answer"),
    title=NAME, lang="en")


def server(input, output, session):
    @render.ui
    def tomorrow():
        p = prediction()
        return ui.p(f"{p['day']}: ", ui.strong(f"{p['value']} {p['unit']}"), f" ({p['model']}, made at {p['made_at']})")

    @render.plot(alt="The last thirty days: what happened and what we had predicted")
    def chart():
        real, ours = read_data()[TARGET].dropna().tail(30), read_predictions()["value"]
        fig, ax = plt.subplots()
        ax.plot(real.index, real, marker="o", markersize=3, label="what happened")
        ax.plot(ours.index, ours, marker="s", markersize=4, linestyle="--", label="our prediction")
        ax.set_ylabel(UNIT)
        ax.legend()
        fig.autofmt_xdate()
        return fig

    @render.ui
    def answer():
        a = what_if(input.wind(), input.sun(), input.warmer())
        return ui.p("The model says ", ui.strong(f"{a['value']} {a['unit']}"), f" for {a['day']}")


app.mount("/", App(page, server))                                  # the page is at the address itself; the API, behind it
