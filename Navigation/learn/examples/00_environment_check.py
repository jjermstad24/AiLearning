"""Module 00 - environment check for the Navigation Lab."""

from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import scipy
import control as ct

OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)


def main() -> None:
    print("numpy      ", np.__version__)
    print("scipy      ", scipy.__version__)
    print("matplotlib ", matplotlib.__version__)
    print("control    ", ct.__version__)
    print("python     ", sys.version.split()[0])

    rng = np.random.default_rng(4)
    dt, n = 0.1, 400
    t = np.arange(n) * dt
    true_p = 1.0 * t
    z = true_p + rng.normal(0.0, 2.0, n)

    x = np.array([0.0, 0.0])
    P = np.diag([10.0, 1.0])
    F = np.array([[1.0, dt], [0.0, 1.0]])
    H = np.array([[1.0, 0.0]])
    Q = np.diag([1e-4, 1e-3])
    R = np.array([[4.0]])
    est, sig = [], []
    for k in range(n):
        x = F @ x
        P = F @ P @ F.T + Q
        S = H @ P @ H.T + R
        K = P @ H.T @ np.linalg.inv(S)
        x = x + (K @ (np.array([z[k]]) - H @ x)).ravel()
        P = (np.eye(2) - K @ H) @ P
        est.append(x.copy())
        sig.append(np.sqrt(P[0, 0]))
    est = np.asarray(est)
    sig = np.asarray(sig)
    print(f"\n1D KF final position error = {abs(est[-1, 0] - true_p[-1]):.2f} m")

    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    ax.plot(t, true_p, color="#9aa3b2", lw=1.2, label="truth")
    ax.scatter(t, z, s=6, color="#4f46e5", alpha=0.35, label="GNSS-like fixes")
    ax.plot(t, est[:, 0], color="#0d9488", label="KF estimate")
    ax.fill_between(t, est[:, 0] - 2 * sig, est[:, 0] + 2 * sig,
                    color="#0d9488", alpha=0.15, label="$\\pm2\\sigma$")
    ax.set(xlabel="time [s]", ylabel="position [m]", title="First fusion: a scalar Kalman filter")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    path = OUT / "00_environment_check.png"
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    print("wrote", path)


if __name__ == "__main__":
    main()
