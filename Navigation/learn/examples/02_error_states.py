"""Module 02 - propagation and navigation error growth."""

from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)


def propagate(accel, dt, n):
    p = np.zeros(2)
    v = np.zeros(2)
    ps, vs = [], []
    for k in range(n):
        a = accel(k * dt)
        p = p + v * dt + 0.5 * a * dt * dt
        v = v + a * dt
        ps.append(p.copy())
        vs.append(v.copy())
    return np.asarray(ps), np.asarray(vs)


def main() -> None:
    dt, n = 0.01, 6000
    t = np.arange(n) * dt

    def accel_true(ti):
        return np.array([2.0, 1.0]) if ti < 10.0 else np.zeros(2)

    def accel_est(ti):
        return accel_true(ti) + np.array([0.05, -0.03])

    p_true, v_true = propagate(accel_true, dt, n)
    p_est, v_est = propagate(accel_est, dt, n)
    p_err = np.linalg.norm(p_est - p_true, axis=1)
    v_err = np.linalg.norm(v_est - v_true, axis=1)
    print(f"final position error = {p_err[-1]:.2f} m")
    print(f"final velocity error = {v_err[-1]:.3f} m/s")

    F = np.array([[0.0, 1.0], [0.0, 0.0]])
    Fd = np.eye(2) + F * dt
    print("discrete F (position/velocity block):\n", Fd)

    fig, (ax_p, ax_v) = plt.subplots(1, 2, figsize=(9.4, 4.0))
    ax_p.plot(t, p_err, color="#4f46e5")
    ax_p.set(xlabel="time [s]", ylabel="position error [m]", title="Open-loop position error")
    ax_p.grid(alpha=0.3)
    ax_v.plot(t, v_err, color="#0d9488")
    ax_v.set(xlabel="time [s]", ylabel="velocity error [m/s]", title="Open-loop velocity error")
    ax_v.grid(alpha=0.3)
    path = OUT / "02_error_states.png"
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    print("wrote", path)


if __name__ == "__main__":
    main()
