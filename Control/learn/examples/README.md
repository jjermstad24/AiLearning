# Examples

Run these from the repository root with `uv`:

```bash
uv run python learn/examples/00_environment_check.py
```

| Script | Module | What it does | Complete? |
| --- | --- | --- | --- |
| `00_environment_check.py` | 00 | Prints versions and simulates one feedback loop | Yes |
| `01_first_order_step.py` | 01 | First-order step responses and time constants | Yes |
| `02_second_order.py` | 02 | Damping, overshoot and settling for a second-order system | Yes |
| `03_pid_tuning.py` | 04 | 1-axis PID lab with saturation, noise, anti-windup | Starter + TODOs |
| `04_state_space_basics.py` | 06 | Poles, controllability, observability, ZOH discretization | Yes |
| `05_satellite_attitude_model.py` | 05 | SymPy derivation and numeric 1-axis model | Yes |
| `06_lqr_attitude.py` | 08 | Pole placement, LQR, observer-based control | Guided demo + TODOs |
| `07_kalman_attitude.py` | 09 | Discrete Kalman filter for angle + rate | Guided demo + TODOs |
| `08_project_starter.py` | 10 | Multi-stage ADCS scaffold: deploy, detumble, acquire, track | Intentionally incomplete |

Figures produced by the scripts are written to `learn/examples/output/`.

Notes:

- The TODOs are the point. Change one thing at a time, predict what will happen, then run.
- `08_project_starter.py` is a skeleton, not a solution. The capstone is yours to build.
- To regenerate the static figures used by the website, run:

```bash
uv run python learn/tools/make_plots.py
```
