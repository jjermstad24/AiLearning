# Navigation Lab

A self-paced navigation and state-estimation course built around a rocket.

## View the site

Open `learn/index.html` directly, or serve it locally:

```bash
uv run python -m http.server 8002 --directory learn
```

Then visit <http://localhost:8002>.

## What is here

```
learn/
  index.html                    roadmap, progress, how the course works
  00-setup.html                 environment and estimator stack tour
  01-frames-coordinates.html
  02-kinematics-error-states.html
  03-sensors-noise.html
  04-inertial-navigation.html
  05-gnss-aiding.html
  06-kalman-refresher.html
  07-extended-kalman.html
  08-ins-gnss-fusion.html
  09-attitude-determination.html
  10-rocket-capstone.html
  11-next-steps.html
  assets/
    style.css, app.js           shared UI, navigation and progress
    plots/*.svg                 static figures generated with matplotlib
  examples/                     runnable scripts and the capstone starter
  tools/make_plots.py           regenerate the SVG figures
```

## Progress

Each module can be marked complete with the button in the top-right corner. Progress is stored in
the browser's `localStorage`, so it is per-browser and needs no server.

## Run the examples

```bash
uv run python learn/examples/00_environment_check.py
uv run python learn/tools/make_plots.py
```

See `learn/examples/README.md` for the full list.
