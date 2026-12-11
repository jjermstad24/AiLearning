"""Module 10 - rocket navigation capstone starter.

This is a scaffold, not a solution. It propagates a truth trajectory, generates IMU and
GNSS measurements and runs a basic error-state filter. The TODO blocks are yours: bias
states, gating, outage handling and consistency checks.
"""

from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)


def accel_profile(t):
    if t < 2.0:
        return 16.0
    if 10.0 <= t < 14.0:
        return -2.0
    return 0.0


def main() -> None:
    rng = np.random.default_rng(2)
    dt, n = 0.02, 2200
    x = np.zeros(3)
    P = np.diag([1.0, 1.0, 0.01])
    F = np.array([[1.0, dt, -0.5 * dt * dt], [0.0, 1.0, -dt], [0.0, 0.0, 1.0]])
    Q = np.diag([1e-4, 1e-3, 1e-7])
    H = np.array([[1.0, 0.0, 0.0]])
    R = np.array([[4.0]])

    p_true = v_true = 0.0
    true_hist, est_hist, gnss_hist = [], [], []
    for k in range(n):
        t = k * dt
        a_true = accel_profile(t) - 9.80665
        p_true += v_true * dt + 0.5 * a_true * dt * dt
        v_true += a_true * dt

        a_meas = a_true + 0.05 + rng.normal(0.0, 0.05)
        x[0] += x[1] * dt + 0.5 * (a_meas - x[2]) * dt * dt
        x[1] += (a_meas - x[2]) * dt
        P = F @ P @ F.T + Q

        # TODO: replace this baseline update with your own fusion and gating.
        if k % 10 == 0:
            z = p_true + rng.normal(0.0, 2.0)
            innovation = z - H @ x
            S = H @ P @ H.T + R
            K = P @ H.T @ np.linalg.inv(S)
            x = x + (K @ innovation).ravel()
            P = (np.eye(3) - K @ H) @ P
            gnss_hist.append((t, z))

        true_hist.append(p_true)
        est_hist.append(x[0])

    true_hist = np.asarray(true_hist)
    est_hist = np.asarray(est_hist)
    err = np.sqrt(np.mean((est_hist[-500:] - true_hist[-500:]) ** 2))
    print(f"RMS position error (last 10 s) = {err:.2f} m")
    print(f"estimated accel bias           = {x[2]:.4f} m/s^2")
    print("TODO: add gyro/attitude, gating, outage handling and NIS checks.")

    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    ax.plot(np.arange(n) * dt, true_hist, color="#9aa3b2", label="truth")
    ax.plot(np.arange(n) * dt, est_hist, color="#4f46e5", label="estimate")
    if gnss_hist:
        g = np.asarray(gnss_hist)
        ax.scatter(g[:, 0], g[:, 1], s=6, color="#0d9488", alpha=0.35, label="GNSS")
    ax.set(xlabel="time [s]", ylabel="vertical position [m]", title="Capstone starter: basic fusion")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    path = OUT / "10_capstone_starter.png"
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    print("wrote", path)


if __name__ == "__main__":
    main()
