# Navigation Lab

A self-paced, hands-on navigation and state-estimation course. The running example is a rocket that
must know where it is, where it is going and how fast it is moving using an IMU, GNSS, barometer and
star tracker.

The course covers frames and coordinate systems, strapdown inertial navigation, GNSS, Kalman and
extended Kalman filters, INS/GNSS fusion, attitude determination and integrity monitoring, then ends
with a navigation capstone you code yourself.

## View the site

Open `learn/index.html` directly, or serve it locally:

```bash
uv run python -m http.server 8002 --directory learn
```

Then visit <http://localhost:8002>.

## Run the examples

```bash
uv run python learn/examples/00_environment_check.py
uv run python learn/tools/make_plots.py
```

See `learn/README.md` and `learn/examples/README.md` for the full list.
