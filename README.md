# Flight Learning Lab

A single learning environment for control, guidance, and navigation. Each lab is a
self-contained `uv` project with a static course site, runnable Python examples, and
generated figures.

## Tracks

| Track | Site | Focus |
| --- | --- | --- |
| Control | [`Control/learn/index.html`](Control/learn/index.html) | Modeling, PID, root locus, frequency response, state space, observers, discrete control |
| Guidance | [`Guidance/learn/index.html`](Guidance/learn/index.html) | Pursuit, PN/APN, waypoints, optimal guidance, intercepts, terminal homing, Monte Carlo |
| Navigation | [`Navigation/learn/index.html`](Navigation/learn/index.html) | Frames, error states, sensors, inertial navigation, GNSS, Kalman filters, INS/GNSS fusion, attitude |

Open [`index.html`](index.html) for the hub page.

## Run a lab

Each lab has its own `pyproject.toml`, `.venv`, and `uv.lock`. Serve the course site from
the lab's `learn/` directory:

```bash
cd Control/learn
python -m http.server 8000
```

```bash
cd Guidance/learn
python -m http.server 8001
```

```bash
cd Navigation/learn
python -m http.server 8002
```

Then visit `http://localhost:8000`, `http://localhost:8001`, or
`http://localhost:8002`.

Run examples from the lab root:

```bash
cd Guidance
uv run python learn/examples/03_proportional_navigation.py
```

Regenerate the SVG figures used by the site:

```bash
cd Navigation
uv run python learn/tools/make_plots.py
```

Or regenerate the PNG figures written by the examples:

```bash
uv run python learn/examples/00_environment_check.py
```

## Layout

```text
Learning/
  index.html            # hub page
  README.md
  Control/
    learn/              # course pages, assets, examples, plots
    pyproject.toml
  Guidance/
    learn/
    pyproject.toml
  Navigation/
    learn/
    pyproject.toml
```

Each `learn/` folder follows the same pattern:

```text
learn/
  index.html
  00-...html ... 11-next-steps.html
  assets/style.css
  assets/app.js
  assets/plots/*.svg
  examples/*.py
  examples/README.md
  tools/make_plots.py
```

## Notes

- Progress is saved in the browser per lab: `control-progress-v1`,
  `guidance-progress-v1`, and `navigation-progress-v1`.
- The labs are sibling projects, not git submodules. `Control` currently has no commits or
  remote, so real submodules would require giving each lab its own repository first.
- The examples are intentionally small and readable. Change a parameter, predict what
  happens, then run the script and compare.
