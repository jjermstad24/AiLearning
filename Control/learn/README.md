# Controls Lab

A self-paced control systems course built around the Python `control` library. The running
project is a 3-axis satellite attitude determination and control system (ADCS).

## View the site

Open `learn/index.html` directly, or serve it locally:

```bash
uv run python -m http.server 8000 --directory learn
```

Then visit <http://localhost:8000>.

## What is here

```
learn/
  index.html              roadmap, progress, how the course works
  00-setup.html           environment and toolbox tour
  01-math-refresher.html  complex numbers, Laplace, eigenvalues
  02-systems-and-signals.html
  03-pid-fundamentals.html
  04-pid-lab.html
  05-modeling-eom.html
  06-state-space.html
  07-stability-frequency.html
  08-controller-design.html
  09-state-estimation.html
  10-satellite-capstone.html
  11-next-steps.html
  assets/
    style.css, app.js     shared UI, navigation and progress
    plots/*.svg           static figures generated with python-control
  examples/               runnable scripts and the capstone starter
  tools/make_plots.py     regenerate the SVG figures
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
