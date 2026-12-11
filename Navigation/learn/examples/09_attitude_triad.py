"""Module 09 - TRIAD attitude fixes with gyro propagation between fixes."""

from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nav_core import (quat_attitude_error, quat_from_euler, quat_from_rotvec,
                      quat_multiply, quat_to_dcm, triad)

OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)


def normalize(v):
    return np.asarray(v, dtype=float) / np.linalg.norm(v)


def main() -> None:
    rng = np.random.default_rng(6)
    dt = 0.01
    n = 6000
    omega_true = np.deg2rad([0.5, 0.2, -0.3])
    gyro_bias = np.deg2rad([0.02, -0.01, 0.03])

    q_true = quat_from_euler(np.deg2rad(20.0), np.deg2rad(-10.0), np.deg2rad(35.0))
    q_est = q_true.copy()

    sun_nav = normalize([1.0, 0.2, -0.3])
    mag_nav = normalize([0.3, 0.8, 0.2])

    errors = []
    for k in range(n):
        t = k * dt
        dq = quat_from_rotvec(omega_true * dt)
        q_true = quat_multiply(q_true, dq)
        q_true = q_true / np.linalg.norm(q_true)

        gyro = omega_true + gyro_bias + rng.normal(0.0, np.deg2rad(0.05), 3)
        q_est = quat_multiply(q_est, quat_from_rotvec(gyro * dt))
        q_est = q_est / np.linalg.norm(q_est)

        if k % 500 == 0 and k > 0:
            C = quat_to_dcm(q_true)
            sun_body = C.T @ sun_nav + rng.normal(0.0, 0.002, 3)
            mag_body = C.T @ mag_nav + rng.normal(0.0, 0.002, 3)
            C_fix = triad(sun_body, mag_body, sun_nav, mag_nav)
            from nav_core import dcm_to_quat
            q_est = dcm_to_quat(C_fix)

        errors.append(np.degrees(quat_attitude_error(q_est, q_true)))

    errors = np.asarray(errors)
    print(f"peak error between fixes = {np.max(errors):.3f} deg")
    print(f"mean error               = {np.mean(errors):.3f} deg")

    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    ax.plot(np.arange(n) * dt, errors, color="#4f46e5")
    for k in range(500, n, 500):
        ax.axvline(k * dt, color="#0d9488", ls=":", lw=1, alpha=0.6)
    ax.set(xlabel="time [s]", ylabel="attitude error [deg]",
           title="Gyro drift with TRIAD fixes every 5 s")
    ax.grid(alpha=0.3)
    path = OUT / "09_attitude.png"
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    print("wrote", path)


if __name__ == "__main__":
    main()
