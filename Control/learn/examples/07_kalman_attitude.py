"""Module 09 — discrete Kalman filter for a 1-axis attitude example.

Run from the repository root:
    uv run python learn/examples/07_kalman_attitude.py

Measurements: noisy angle and rate (a star tracker + gyro simplification).
State:        x = [theta, theta_dot]
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import control as ct

OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)

DT = 0.02
T_END = 12.0
J = 0.05

A = np.array([[0.0, 1.0], [0.0, 0.0]])
B = np.array([[0.0], [1.0 / J]])
H = np.eye(2)
AD = np.eye(2) + A * DT
BD = B * DT

# TODO: tune these. Increase Q to trust measurements more; increase R to trust
# the model more. Watch the +-2 sigma band and the RMS error.
Q = np.diag([1e-6, 4e-5])
R = np.diag([2e-3, 4e-4])


def main() -> None:
    rng = np.random.default_rng(7)
    n = int(T_END / DT)
    t = np.arange(n) * DT
    u = 0.01 * np.sin(0.4 * t)

    x_true = np.array([0.8, 0.0])
    x_hat = np.array([0.0, 0.0])
    P = np.diag([1.0, 1.0])

    truth = np.zeros((n, 2))
    est = np.zeros((n, 2))
    sig = np.zeros((n, 2))

    for k in range(n):
        x_true = AD @ x_true + BD.flatten() * u[k] + rng.multivariate_normal([0, 0], Q)
        z = H @ x_true + rng.multivariate_normal([0, 0], R)

        # predict
        x_pred = AD @ x_hat + BD.flatten() * u[k]
        P_pred = AD @ P @ AD.T + Q

        # update
        S = H @ P_pred @ H.T + R
        K = P_pred @ H.T @ np.linalg.inv(S)
        x_hat = x_pred + K @ (z - H @ x_pred)
        P = (np.eye(2) - K @ H) @ P_pred

        truth[k] = x_true
        est[k] = x_hat
        sig[k] = np.sqrt(np.diag(P))

    rms_angle = np.sqrt(np.mean((truth[:, 0] - est[:, 0]) ** 2))
    rms_rate = np.sqrt(np.mean((truth[:, 1] - est[:, 1]) ** 2))
    print(f"RMS angle error: {rms_angle:.4f} rad")
    print(f"RMS rate  error: {rms_rate:.4f} rad/s")

    # Steady-state gain from the control library, for comparison with the
    # average gain seen in the loop.
    L_ss, P_ss, _ = ct.dlqe(AD, np.eye(2), H, Q, R)
    print("\nsteady-state dlqe gain L =")
    print(np.round(L_ss, 4))

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7.6, 5.8), sharex=True)
    ax1.plot(t, truth[:, 0], color="#9aa3b2", lw=1.2, label="true angle")
    ax1.plot(t, est[:, 0], color="#4f46e5", lw=1.8, label="estimate")
    ax1.fill_between(
        t,
        est[:, 0] - 2 * sig[:, 0],
        est[:, 0] + 2 * sig[:, 0],
        color="#4f46e5",
        alpha=0.15,
        label="+-2 sigma",
    )
    ax1.set_ylabel("angle [rad]")
    ax1.set_title("Kalman filter: noisy angle + rate measurements")
    ax1.legend(loc="upper right", ncol=3, fontsize=8)
    ax1.grid(alpha=0.3)

    ax2.plot(t, truth[:, 1], color="#9aa3b2", lw=1.2, label="true rate")
    ax2.plot(t, est[:, 1], color="#0d9488", lw=1.8, label="estimate")
    ax2.fill_between(
        t,
        est[:, 1] - 2 * sig[:, 1],
        est[:, 1] + 2 * sig[:, 1],
        color="#0d9488",
        alpha=0.15,
        label="+-2 sigma",
    )
    ax2.set_xlabel("time [s]")
    ax2.set_ylabel("rate [rad/s]")
    ax2.legend(loc="upper right", ncol=3, fontsize=8)
    ax2.grid(alpha=0.3)

    path = OUT / "07_kalman.png"
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    print("wrote", path)

    print()
    print("TODO: add a constant gyro bias and show the estimate drifts unless")
    print("      bias is added to the state. Then estimate [theta, rate, bias].")


if __name__ == "__main__":
    main()
