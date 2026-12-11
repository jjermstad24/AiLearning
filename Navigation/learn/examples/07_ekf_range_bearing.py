"""Module 07 - an extended Kalman filter for range and bearing."""

from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)


def wrap(a):
    return (a + np.pi) % (2.0 * np.pi) - np.pi


def main() -> None:
    rng = np.random.default_rng(12)
    dt, n = 0.1, 500
    F = np.array([[1.0, 0.0, dt, 0.0], [0.0, 1.0, 0.0, dt],
                  [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]])
    Q = np.diag([0.01, 0.01, 0.05, 0.05])
    R = np.diag([4.0, np.deg2rad(1.5) ** 2])

    x_true = np.array([800.0, 300.0, -8.0, 22.0])
    x = np.array([790.0, 310.0, -5.0, 18.0])
    P = np.diag([100.0, 100.0, 9.0, 9.0])

    truth, est, sig, ellipses = [], [], [], []
    for k in range(n):
        x_true = F @ x_true
        r = x_true[:2]
        rng_true = float(np.linalg.norm(r))
        bearing = float(np.arctan2(r[1], r[0]))
        z = np.array([rng_true + rng.normal(0, 2.0), bearing + rng.normal(0, np.deg2rad(1.5))])

        x = F @ x
        P = F @ P @ F.T + Q
        px, py = x[0], x[1]
        rr = max(np.hypot(px, py), 1e-6)
        h = np.array([rr, np.arctan2(py, px)])
        H = np.array([[px / rr, py / rr, 0.0, 0.0],
                      [-py / rr**2, px / rr**2, 0.0, 0.0]])
        innovation = z - h
        innovation[1] = wrap(innovation[1])
        S = H @ P @ H.T + R
        K = P @ H.T @ np.linalg.inv(S)
        x = x + K @ innovation
        P = (np.eye(4) - K @ H) @ P

        truth.append(x_true[:2].copy())
        est.append(x[:2].copy())
        sig.append(np.sqrt(np.trace(P[:2, :2])))
        if k % 50 == 0:
            ellipses.append((x[:2].copy(), P[:2, :2].copy()))

    truth = np.asarray(truth)
    est = np.asarray(est)
    print(f"final position error = {np.linalg.norm(est[-1] - truth[-1]):.2f} m")

    fig, ax = plt.subplots(figsize=(6.8, 5.2))
    ax.plot(truth[:, 0], truth[:, 1], color="#9aa3b2", lw=1.2, label="truth")
    ax.plot(est[:, 0], est[:, 1], color="#4f46e5", label="EKF")
    ax.plot(0, 0, "s", color="#d97706", label="sensor")
    theta = np.linspace(0, 2 * np.pi, 80)
    for center, cov in ellipses:
        vals, vecs = np.linalg.eigh(cov)
        pts = (vecs @ np.diag(np.sqrt(vals)) @ np.vstack([np.cos(theta), np.sin(theta)])).T
        ax.plot(center[0] + 2 * pts[:, 0], center[1] + 2 * pts[:, 1],
                color="#0d9488", lw=1.0, alpha=0.8)
    ax.set(xlabel="east [m]", ylabel="north [m]", title="Range-bearing EKF with $2\\sigma$ ellipses")
    ax.axis("equal")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    path = OUT / "07_ekf.png"
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    print("wrote", path)


if __name__ == "__main__":
    main()
