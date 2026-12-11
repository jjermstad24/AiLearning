# Guidance Lab

A self-paced, hands-on guidance course built around a guided model rocket. The running example is a
small rocket that boosts off a rail, flies a midcourse path through waypoints, then homes on a moving
target with a seeker.

The course starts with frames and line-of-sight geometry, builds up pursuit and proportional
navigation, then moves through trajectory shaping, optimal guidance and intercept geometry, and
finishes with a terminal-homing capstone you code yourself.

## View the site

Open `learn/index.html` directly, or serve it locally:

```bash
uv run python -m http.server 8001 --directory learn
```

Then visit <http://localhost:8001>.

## Run the examples

```bash
uv run python learn/examples/00_environment_check.py
uv run python learn/tools/make_plots.py
```

See `learn/README.md` and `learn/examples/README.md` for the full list.
