"""Module 08 - INS/GNSS fusion with innovation gating and a fault."""

from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)


def accel_profile(t):
    if t < 4.0:
        return 15.0
    if t < 10.0:
        return -3.0
    if 25.0 <= t < 30.0:
        return -2.0
    return 0.0


def kalman_update(x, P, z, H, R, gate=None):
    innovation = z - H @ x
    S = H @ P @ H.T + R
    nis = float(innovation.T @ np.linalg.inv(S) @ innovation)
    if gate is not None and nis > gate:
        return x, P, nis, False
    K = P @ H.T @ np.linalg.inv(S)
    x = x + K @ innovation
    P = (np.eye(3) - K @ H) @ P
    return x, P, nis, True


def run(gate):
    rng = np.random.default_rng(5)
    dt, n = 0.02, 2500
    F = np.array([[1.0, dt, -0.5 * dt * dt], [0.0, 1.0, -dt], [0.0, 0.0, 1.0]])
    Q = np.diag([1e-4, 1e-3, 1e-7])
    Rp = np.array([[4.0]])
    Rv = np.array([[0.09]])
    Hp = np.array([[1.0, 0.0, 0.0]])
    Hv = np.array([[0.0, 1.0, 0.0]])

    x = np.zeros(3)
    P = np.diag([1.0, 1.0, 0.01])
    p_true = v_true = 0.0
    p_est_hist, p_true_hist, gnss_hist = [], [], []
    bias_hist, rejections = [], 0

    for k in range(n):
        t = k * dt
        a_true = accel_profile(t) - 9.80665
        p_true = p_true + v_true * dt + 0.5 * a_true * dt * dt
        v_true = v_true + a_true * dt

        a_meas = a_true + 0.05 + rng.normal(0.0, 0.05)
        x[0] += x[1] * dt + 0.5 * (a_meas - x[2]) * dt * dt
        x[1] += (a_meas - x[2]) * dt
        P = F @ P @ F.T + Q

        if abs((t * 5) - round(t * 5)) < 1e-9 and not (32.0 <= t < 38.0):
            z_p = p_true + rng.normal(0.0, 2.0)
            if 20.0 <= t < 25.0:
                z_p += 40.0
            z_v = v_true + rng.normal(0.0, 0.3)
            if gate is None or t < 2.0:
                x, P, _, ok_p = kalman_update(x, P, np.array([z_p]), Hp, Rp, None)
            else:
                x, P, _, ok_p = kalman_update(x, P, np.array([z_p]), Hp, Rp, gate)
            if not ok_p:
                rejections += 1
            x, P, _, _ = kalman_update(x, P, np.array([z_v]), Hv, Rv, None)
            gnss_hist.append((t, z_p))

        p_est_hist.append(x[0])
        p_true_hist.append(p_true)
        bias_hist.append(x[2])

    return {
        "t": np.arange(n) * dt,
        "true": np.asarray(p_true_hist),
        "est": np.asarray(p_est_hist),
        "bias": np.asarray(bias_hist),
        "gnss": np.asarray(gnss_hist),
        "rejections": rejections,
    }


def main() -> None:
    gated = run(gate=12.0)
    ungated = run(gate=None)

    err_g = np.sqrt(np.mean((gated["est"][-1000:] - gated["true"][-1000:]) ** 2))
    err_u = np.sqrt(np.mean((ungated["est"][-1000:] - ungated["true"][-1000:]) ** 2))
    print(f"gated   RMS error (last 20 s) = {err_g:.2f} m, rejections = {gated['rejections']}")
    print(f"ungated RMS error (last 20 s) = {err_u:.2f} m")
    print(f"gated bias estimate           = {gated['bias'][-1]:.4f} m/s^2")

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7.6, 6.0), sharex=True,
                                   gridspec_kw={"height_ratios": [2, 1]})
    ax1.plot(gated["t"], gated["true"], color="#9aa3b2", lw=1.2, label="truth")
    ax1.plot(ungated["t"], ungated["est"], color="#d97706", lw=1.0, alpha=0.8, label="ungated")
    ax1.plot(gated["t"], gated["est"], color="#4f46e5", label="gated")
    if len(gated["gnss"]):
        ax1.scatter(gated["gnss"][:, 0], gated["gnss"][:, 1], s=6, color="#0d9488",
                    alpha=0.35, label="GNSS")
    ax1.axvspan(20.0, 25.0, color="#fca5a5", alpha=0.15)
    ax1.axvspan(32.0, 38.0, color="#cbd5e1", alpha=0.25)
    ax1.set(ylabel="vertical position [m]", title="INS/GNSS fusion with a GNSS fault and outage")
    ax1.grid(alpha=0.3)
    ax1.legend(fontsize=8, ncol=2)

    ax2.plot(gated["t"], gated["bias"], color="#0d9488")
    ax2.axhline(0.05, color="#9aa3b2", ls="--", lw=1, label="true bias")
    ax2.set(xlabel="time [s]", ylabel="bias estimate [m/s$^2$]")
    ax2.grid(alpha=0.3)
    ax2.legend(fontsize=8)

    path = OUT / "08_ins_gnss_fusion.png"
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    print("wrote", path)


if __name__ == "__main__":
    main()
