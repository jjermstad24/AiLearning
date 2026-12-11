"""Module 08 — pole placement, LQR, and observer-based control for one axis.

Run from the repository root:
    uv run python learn/examples/06_lqr_attitude.py

This is a guided demo. TODOs mark where to experiment.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import control as ct

OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)

J = 0.05
A = np.array([[0.0, 1.0], [0.0, 0.0]])
B = np.array([[0.0], [1.0 / J]])
C = np.array([[1.0, 0.0]])


def feedforward(K):
    Acl = A - B @ K
    return 1.0 / np.asarray(ct.dcgain(ct.ss(Acl, B, C, 0))).item()


def closed_loop(K):
    Acl = A - B @ K
    return ct.ss(Acl, B * feedforward(K), C, 0)


def simulate_observer(K, L, N, t_end=10.0, dt=0.001, reference=1.0):
    """Plant + observer in one fixed-step loop."""
    n = int(t_end / dt)
    t = np.arange(n) * dt
    x = np.zeros(2)
    xhat = np.zeros(2)
    y_log = np.zeros(n)
    xhat_log = np.zeros(n)

    for k in range(n):
        y = C @ x
        u = float(np.asarray(-K @ xhat).squeeze() + N * reference)
        x = x + dt * (A @ x + B.flatten() * u)
        xhat = xhat + dt * (
            A @ xhat + B.flatten() * u + L.flatten() * (y - C @ xhat)
        )
        y_log[k] = y[0]
        xhat_log[k] = xhat[0]
    return t, y_log, xhat_log


def main() -> None:
    print("Plant poles:", np.linalg.eigvals(A))

    desired = [-1.2 + 0.9j, -1.2 - 0.9j]
    K_pp = ct.place(A, B, desired)
    print("pole-placement K =", K_pp)
    print("closed-loop poles:", np.linalg.eigvals(A - B @ K_pp))

    Q = np.diag([20.0, 2.0])
    R = np.array([[1.0]])
    K_lqr, P, eigs = ct.lqr(A, B, Q, R)
    print("\nLQR K =", K_lqr)
    print("LQR closed-loop poles:", eigs)

    # TODO: change Q and R. Which state is being punished, and what happens
    # to the gain, settling time and peak torque?
    L = ct.place(A.T, C.T, [-3.0, -5.0]).T
    print("\nobserver L =", L)
    print("observer poles:", np.linalg.eigvals(A - L @ C))

    t = np.linspace(0, 10, 1001)
    r_pp = ct.step_response(closed_loop(K_pp), T=t)
    r_lqr = ct.step_response(closed_loop(K_lqr), T=t)

    fig, ax = plt.subplots(figsize=(7.4, 4))
    ax.plot(r_pp.time, np.asarray(r_pp.outputs).squeeze(), label="pole placement")
    ax.plot(r_lqr.time, np.asarray(r_lqr.outputs).squeeze(), label="LQR")
    ax.axhline(1.0, color="#9aa3b2", ls="--", lw=1)
    ax.set(xlabel="time [s]", ylabel="angle [rad]", title="State feedback: pole placement vs LQR")
    ax.legend(loc="lower right")
    ax.grid(alpha=0.3)

    path = OUT / "06_lqr_vs_pole_placement.png"
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    print("wrote", path)

    t, y, xhat = simulate_observer(K_lqr, L, feedforward(K_lqr))
    fig, ax = plt.subplots(figsize=(7.4, 4))
    ax.plot(t, y, label="plant output")
    ax.plot(t, xhat, "--", label="observer angle estimate")
    ax.axhline(1.0, color="#9aa3b2", ls=":", lw=1)
    ax.set(xlabel="time [s]", ylabel="angle [rad]", title="Observer-based control from a zero initial estimate")
    ax.legend(loc="lower right")
    ax.grid(alpha=0.3)

    path = OUT / "06_observer_based.png"
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    print("wrote", path)

    print()
    print("TODO: add a constant disturbance torque and integral action, then show")
    print("      the steady-state angle error goes to zero.")


if __name__ == "__main__":
    main()
