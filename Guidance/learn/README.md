# Guidance Lab

A self-paced guidance course built around a guided model rocket.

## View the site

Open `learn/index.html` directly, or serve it locally:

```bash
uv run python -m http.server 8001 --directory learn
```

Then visit <http://localhost:8001>.

## What is here

```
learn/
  index.html                    roadmap, progress, how the course works
  00-setup.html                 environment and simulation stack tour
  01-frames-relative-motion.html
  02-pursuit-los.html
  03-proportional-navigation.html
  04-augmented-pn.html
  05-trajectory-shaping.html
  06-optimal-guidance.html
  07-intercept-lambert.html
  08-terminal-homing.html
  09-tuning-robustness.html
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
