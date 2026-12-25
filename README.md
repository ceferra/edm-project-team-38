# Team 38: a test of the course

This is not a real team. We use it to try the steps that every team follows. It says how much of tomorrow's electricity in Spain will be renewable.

This is the repository of a service that says something about tomorrow's electricity in Spain, every day. It works from the first minute, and it is not good: the model is old, nobody checks the data and nobody looks at the errors. That is your project.

## Start

1. **Hide your email.** All of you, before anything else: in your GitHub account, *Settings*, *Emails*, tick *Keep my email addresses private* and *Block command line pushes that expose my email*. If not, your address goes into the first change, and everybody can see it. The name of your profile is seen too.
2. **Your copy.** In the page of the template, press *Use this template*, *Create a new repository*. It has to be **public**: no names, no passwords. In the *Settings* of the repository, *Collaborators*, add the rest of the team. All of you: *Watch*, *All Activity*, so that you get the warnings.
3. **Your task.** In `settings.json` write the number of your team and what you predict (`target`): `renewable`, `wind`, `solar`, `hydro`, `gas`, `demand` or `co2`. In `.github/workflows/daily.yml`, change the minute, as it says there.
4. **The first prediction.** In the tab *Actions*, choose *daily* and press *Run workflow*. A couple of minutes later there is a new line in `predictions.csv`. From now on it happens by itself every day.
5. **On the Internet.** The one who made the copy signs up in [render.com](https://render.com) with the GitHub account: you do not need a card.
   - Press *New*, *Web Service*, *GitHub*. GitHub asks where to install Render: choose your account, *Only select repositories*, and your copy. Now your copy is in the list: press it.
   - Language: *Docker*. Compute: *Free*. **The plan that comes marked costs money: before you go on, look down and see that it says $0.**
   - In *Advanced*, health check path: `/health`, and *Auto-Deploy*: *After CI Checks Pass*.
   - Press *Deploy web service*. In a minute or two, your page is at the address that you see there.
6. **Tell the course where you are.** In [the repository of the data](https://github.com/ceferra/edm-energy-data), *Issues*, *New issue*, fill in the form *Our team*. That evening your team is in [the table of the services](https://github.com/ceferra/edm-energy-data/blob/main/STATUS.md).

## Work

In your computer, or in the browser with *Code*, *Codespaces*:

```
pip install -r requirements.txt               # Python 3.12 or later
uvicorn app:app --reload                      # the page, in http://127.0.0.1:8000, and the API in /docs
python daily.py                               # tomorrow's prediction
python train.py v2 2026-03-01 2027-04-30      # a new version of the model: name, first day and last day
pytest                                        # the tests
```

A change goes out when you push it: GitHub runs the tests and, if they pass, Render publishes it. It takes a minute and a half. If a test fails, the old version stays.

| | |
|---|---|
| `settings.json` | Your team, what you predict and which version of the model is in service |
| `energy.py` | Reads the data and prepares what the model needs |
| `train.py`, `models/` | Trains a version; all the versions. You inherit `v1` |
| `daily.py`, `predictions.csv` | The daily run, and what it has said. **Do not change the first four columns of `predictions.csv`**: the course reads them |
| `app.py` | The service: the API and the page |
| `tests/` | What has to be true before a change goes out |
| `MODEL_CARD.md`, `INCIDENTS.md` | For you to fill in |
| `Dockerfile`, `requirements.txt` | The box in which it travels |
| `.github/workflows/` | What GitHub does by itself: the daily run and the tests |

## The data

One file for everybody: <https://github.com/ceferra/edm-energy-data>. It explains each column. It is new every morning, after nine. The last row is tomorrow. In *History* you can see what changed each day.

## If something does not work

- **The daily run is red.** Open it in *Actions* and read the last lines. GitHub also sends an email to the person who changed the hour in `daily.yml`.
- **Render says that a deploy has failed.** The old version stays. Open it in *Deploys* and read the last lines.
- **The page takes half a minute to open.** The free computer goes to sleep after 15 minutes without visits, and the first visit wakes it up. While it sleeps, it forgets the files that your service has written there: what you want to keep goes in the repository.
- **The page does not show today's prediction.** It keeps what it reads for ten minutes.
- **`git push` is rejected.** The daily run has written in the repository: `git pull --rebase`, and again.
- **`git push` says that it would publish a private email.** In your computer, `git config --global user.email` and the private address that GitHub gives you in *Settings*, *Emails*. Then `git commit --amend --reset-author --no-edit`, and push again.
- **The new version is worse.** In `settings.json`, write the name of the old one and push. The button *Rollback* of Render is faster, but it switches off *Auto-Deploy*: turn it on again in *Settings*, or your next changes will not go out.
- **You want to repeat an old day.** You need the file of that day: in the repository of the data, open `data.csv`, *History*, the day that you want, *View file* and *Raw*, and copy the address. Then `TODAY=2027-05-06 DATA=address python daily.py`. In Windows, first `$env:TODAY="2027-05-06"`, then `$env:DATA="address"`, and then `python daily.py`.
