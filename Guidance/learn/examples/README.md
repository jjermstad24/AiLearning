# Examples

Run these from the repository root with `uv`:

```bash
uv run python learn/examples/00_environment_check.py
```

| Script | Module | What it does | Complete? |
| --- | --- | --- | --- |
| `00_environment_check.py` | 00 | Prints versions and flies one PN intercept | Yes |
| `01_relative_motion.py` | 01 | Range, closing velocity and LOS rate for a crossing target | Yes |
| `02_pursuit.py` | 02 | Pure pursuit, deviated pursuit and a collision course | Yes |
| `03_proportional_navigation.py` | 03 | Sweeps the navigation constant and reports miss and effort | Yes |
| `04_augmented_pn.py` | 04 | PN versus APN against a maneuvering target | Yes |
| `05_waypoints.py` | 05 | Waypoint following with cross-track error, then terminal handoff | Yes |
| `06_optimal_guidance.py` | 06 | ZEM guidance versus PN with a target maneuver | Yes |
| `07_intercept_lambert.py` | 07 | Predicted intercept point (iterative and quadratic) and a Lambert solve | Yes |
| `08_terminal_homing.py` | 08 | Noisy bearing seeker, raw differentiation versus alpha-beta filtering | Yes |
| `09_monte_carlo.py` | 09 | 200-trial dispersion study over the navigation constant | Yes |
| `10_capstone_starter.py` | 10 | Midcourse + terminal scaffold with TODO blocks | Intentionally incomplete |

Figures produced by the scripts are written to `learn/examples/output/`.

Notes:

- `guidance_core.py` holds the shared 2D simulation used by most examples.
- The TODOs in the capstone are the point. Change one thing at a time, predict, then run.
- To regenerate the static figures used by the website, run:

```bash
uv run python learn/tools/make_plots.py
```
