# Examples

Run these from the repository root with `uv`:

```bash
uv run python learn/examples/00_environment_check.py
```

| Script | Module | What it does | Complete? |
| --- | --- | --- | --- |
| `00_environment_check.py` | 00 | Prints versions and runs a 1D Kalman filter | Yes |
| `01_frames.py` | 01 | Geodetic/ECEF/NED conversion, quaternion roundtrip, TRIAD sanity | Yes |
| `02_error_states.py` | 02 | Truth versus nominal propagation and error growth | Yes |
| `03_sensors.py` | 03 | Sensor bias, white noise, random walk and an Allan deviation curve | Yes |
| `04_inertial_navigation.py` | 04 | Vertical dead reckoning for several accelerometer biases | Yes |
| `05_gnss.py` | 05 | Least-squares pseudorange fix, DOP and an error ellipse | Yes |
| `06_kalman_1d.py` | 06 | Scalar Kalman filter, covariance and gain | Yes |
| `07_ekf_range_bearing.py` | 07 | Extended Kalman filter with a bearing Jacobian | Yes |
| `08_ins_gnss_fusion.py` | 08 | INS/GNSS fusion with innovation gating, a fault and an outage | Yes |
| `09_attitude_triad.py` | 09 | TRIAD fixes with gyro propagation between updates | Yes |
| `10_capstone_starter.py` | 10 | Fusion scaffold with TODO blocks | Intentionally incomplete |

Figures produced by the scripts are written to `learn/examples/output/`.

Notes:

- `nav_core.py` holds the shared frame, quaternion and geodesy helpers.
- The TODOs in the capstone are the point. Change one thing at a time, predict, then run.
- To regenerate the static figures used by the website, run:

```bash
uv run python learn/tools/make_plots.py
```
