"""Module 06 - a one-dimensional Kalman filter and the trust trade-off."""

from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)


def run_filter(z, dt, q, r):
    n = len(z)
    x = np.array([0.0, 0.0])
    P = np.diag([25.0, 1.0])
    F = np.array([[1.0, dt], [0.0, 1.0]])
    H = np.array([[1.0, 0.0]])
    Q = np.diag([q, q * 10.0])
    R = np.array([[r]])
    est, sig, gains = [], [], []
    for k in range(n):
        x = F @ x
        P = F @ P @ F.T + Q
        S = H @ P @ H.T + R
        K = P @ H.T @ np.linalg.inv(S)
        x = x + (K @ (np.array([z[k]]) - H @ x)).ravel()
        P = (np.eye(2) - K @ H) @ P
        est.append(x[0])
        sig.append(np.sqrt(P[0, 0]))
        gains.append(K[0, 0])
    return np.asarray(est), np.asarray(sig), np.asarray(gains)


def main() -> None:
    rng = np.random.default_rng(3)
    dt, n = 0.1, 300
    t = np.arange(n) * dt
    true_p = 0.5 * 1.0 * t**2
    z = true_p + rng.normal(0.0, 3.0, n)

    est, sig, gain = run_filter(z, dt, q=1e-3, r=9.0)
    print(f"final estimate error = {abs(est[-1] - true_p[-1]):.2f} m")
    print(f"final gain           = {gain[-1]:.3f}")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.4, 4.0))
    ax1.plot(t, true_p, color="#9aa3b2", label="truth")
    ax1.scatter(t, z, s=8, color="#4f46e5", alpha=0.35, label="measurements")
    ax1.plot(t, est, color="#0d9488", label="estimate")
    ax1.fill_between(t, est - 2 * sig, est + 2 * sig, color="#0d9488", alpha=0.15,
                     label="$\\pm2\\sigma$")
    ax1.set(xlabel="time [s]", ylabel="position [m]", title="Kalman filter estimate")
    ax1.grid(alpha=0.3)
    ax1.legend(fontsize=7)

    ax2.plot(t, gain, color="#d97706")
    ax2.set(xlabel="time [s]", ylabel="Kalman gain", title="The gain settles as uncertainty falls")
    ax2.grid(alpha=0.3)

    path = OUT / "06_kalman_1d.png"
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    print("wrote", path)


if __name__ == "__main__":
    main()
