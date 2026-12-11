"""Regenerate the SVG figures used by the Navigation Lab site."""

from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
from nav_core import (G0, dcm_body_to_ned, ecef_to_ned, geodetic_to_ecef, quat_attitude_error,
                      quat_from_euler, quat_from_rotvec, quat_multiply, quat_to_dcm, triad)

OUT = Path(__file__).resolve().parents[1] / "assets" / "plots"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.edgecolor": "#cfd6e4",
    "axes.labelcolor": "#1f2937",
    "axes.titleweight": "bold",
    "axes.titlesize": 12,
    "axes.labelsize": 10,
    "axes.grid": True,
    "grid.color": "#e6eaf2",
    "grid.linewidth": 0.8,
    "xtick.color": "#4b5563",
    "ytick.color": "#4b5563",
    "legend.frameon": False,
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "lines.linewidth": 2.0,
    "svg.fonttype": "none",
})

COLORS = ["#4f46e5", "#0d9488", "#d97706", "#db2777", "#2563eb"]


def save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / name, format="svg", bbox_inches="tight")
    plt.close(fig)
    print("wrote", name)


def plot_frames():
    C = dcm_body_to_ned(np.radians(20), np.radians(-10), np.radians(35))
    fig, ax = plt.subplots(figsize=(6.4, 5.2))
    ax.arrow(0, 0, 1, 0, head_width=0.06, color=COLORS[0], length_includes_head=True)
    ax.text(1.02, 0, "north", color=COLORS[0])
    ax.arrow(0, 0, 0, 1, head_width=0.06, color=COLORS[1], length_includes_head=True)
    ax.text(0, 1.04, "east", color=COLORS[1])
    body = C.T @ np.array([1.0, 0.0, 0.0])
    ax.arrow(0, 0, body[0], body[1], head_width=0.06, color=COLORS[2], length_includes_head=True)
    ax.text(body[0] * 1.05, body[1] * 1.05, "body x", color=COLORS[2])
    ax.set(xlim=(-0.4, 1.4), ylim=(-0.4, 1.4), aspect="equal",
           xlabel="north [unit]", ylabel="east [unit]", title="NED and body axes on the tangent plane")
    save(fig, "frames_ned.svg")


def plot_error_growth():
    dt, n = 0.01, 4000
    t = np.arange(n) * dt
    a_true = np.array([2.0, 1.0])
    a_bias = np.array([0.05, -0.03])
    p = v = np.zeros(2)
    pe = ve = np.zeros(2)
    err_p, err_v = [], []
    for _ in range(n):
        p = p + v * dt + 0.5 * a_true * dt * dt
        v = v + a_true * dt
        pe = pe + ve * dt + 0.5 * (a_true + a_bias) * dt * dt
        ve = ve + (a_true + a_bias) * dt
        err_p.append(np.linalg.norm(pe - p))
        err_v.append(np.linalg.norm(ve - v))
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    ax.plot(t, err_p, color=COLORS[0], label="position")
    ax.plot(t, err_v, color=COLORS[1], label="velocity")
    ax.set(xlabel="time [s]", ylabel="error", title="Open-loop error from a small acceleration bias")
    ax.legend(fontsize=8)
    save(fig, "error_growth.svg")


def plot_allan():
    rng = np.random.default_rng(4)
    dt, n = 0.01, 60_000
    gyro = 0.02 + np.cumsum(rng.normal(0.0, 1e-5, n)) + rng.normal(0.0, 0.05, n)
    taus, adev = [], []
    for m in np.unique(np.logspace(0, 3.5, 40).astype(int)):
        if m * 2 > n:
            break
        means = gyro[: (n // m) * m].reshape(-1, m).mean(axis=1)
        taus.append(m * dt)
        adev.append(np.sqrt(0.5 * np.mean(np.diff(means) ** 2)))
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    ax.loglog(taus, adev, "o-", ms=3, color=COLORS[0])
    ax.set(xlabel="averaging time [s]", ylabel="Allan deviation [deg/s]", title="Gyro Allan deviation")
    ax.grid(alpha=0.3, which="both")
    save(fig, "allan_deviation.svg")


def plot_ins_drift():
    dt, n = 0.01, 6000
    t = np.arange(n) * dt
    prof = np.where(t < 3.0, 18.0, 0.0)
    p = v = 0.0
    truth = []
    for a in prof - G0:
        p = p + v * dt + 0.5 * a * dt * dt
        v = v + a * dt
        truth.append(p)
    truth = np.asarray(truth)
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    for bias, color in [(0.001, COLORS[0]), (0.01, COLORS[1]), (0.1, COLORS[2])]:
        pe = ve = 0.0
        est = []
        for a in prof + bias - G0:
            pe = pe + ve * dt + 0.5 * a * dt * dt
            ve = ve + a * dt
            est.append(pe)
        ax.plot(t, np.asarray(est) - truth, color=color, label=f"bias = {bias} m/s$^2$")
    ax.set(xlabel="time [s]", ylabel="position error [m]", title="Inertial drift from accelerometer bias")
    ax.legend(fontsize=8)
    save(fig, "ins_drift.svg")


def plot_gnss_dop():
    true = np.array([1000.0, 2000.0, 500.0])
    sats = np.array([[20e6, 10e6, 15e6], [-15e6, 18e6, 12e6], [10e6, -20e6, 14e6],
                     [-18e6, -12e6, 16e6], [15e6, 15e6, -10e6], [-12e6, -18e6, -8e6]])
    d = sats - true
    r = np.linalg.norm(d, axis=1)
    h = np.column_stack([-d / r[:, None], np.ones(len(r))])
    cov = np.linalg.inv(h.T @ h) * 4.0
    dirs = d[:, :2] / np.linalg.norm(d[:, :2], axis=1)[:, None]
    fig, ax = plt.subplots(figsize=(6.6, 5.0))
    ax.scatter(dirs[:, 0], dirs[:, 1], color=COLORS[0], label="satellite direction")
    theta = np.linspace(0, 2 * np.pi, 200)
    vals, vecs = np.linalg.eigh(cov[:2, :2])
    ellipse = (vecs @ np.diag(np.sqrt(vals)) @ np.vstack([np.cos(theta), np.sin(theta)])).T
    ax.plot(ellipse[:, 0] * 500.0, ellipse[:, 1] * 500.0, color=COLORS[1],
            label="error ellipse (x500)")
    ax.set(xlim=(-1.2, 1.2), ylim=(-1.2, 1.2), aspect="equal", xlabel="east direction",
           ylabel="north direction", title="Geometry sets dilution of precision")
    ax.legend(fontsize=8)
    save(fig, "gnss_dop.svg")


def plot_kalman_1d():
    rng = np.random.default_rng(3)
    dt, n = 0.1, 300
    t = np.arange(n) * dt
    true = 0.5 * t**2
    z = true + rng.normal(0, 3.0, n)
    x = np.array([0.0, 0.0])
    P = np.diag([25.0, 1.0])
    F = np.array([[1.0, dt], [0.0, 1.0]])
    H = np.array([[1.0, 0.0]])
    Q = np.diag([1e-3, 1e-2])
    R = np.array([[9.0]])
    est, sig = [], []
    for k in range(n):
        x = F @ x
        P = F @ P @ F.T + Q
        K = P @ H.T @ np.linalg.inv(H @ P @ H.T + R)
        x = x + (K @ (np.array([z[k]]) - H @ x)).ravel()
        P = (np.eye(2) - K @ H) @ P
        est.append(x[0])
        sig.append(np.sqrt(P[0, 0]))
    est, sig = np.asarray(est), np.asarray(sig)
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    ax.plot(t, true, color="#9aa3b2", label="truth")
    ax.scatter(t, z, s=7, color=COLORS[0], alpha=0.3, label="measurements")
    ax.plot(t, est, color=COLORS[1], label="estimate")
    ax.fill_between(t, est - 2 * sig, est + 2 * sig, color=COLORS[1], alpha=0.15, label="$\\pm2\\sigma$")
    ax.set(xlabel="time [s]", ylabel="position [m]", title="Kalman filter: state and uncertainty")
    ax.legend(fontsize=7)
    save(fig, "kalman_1d.svg")


def plot_ekf():
    rng = np.random.default_rng(12)
    dt, n = 0.1, 400
    F = np.array([[1, 0, dt, 0], [0, 1, 0, dt], [0, 0, 1, 0], [0, 0, 0, 1]], dtype=float)
    Q = np.diag([0.01, 0.01, 0.05, 0.05])
    R = np.diag([4.0, np.deg2rad(1.5) ** 2])
    truth = np.array([800.0, 300.0, -8.0, 22.0])
    x = np.array([790.0, 310.0, -5.0, 18.0])
    P = np.diag([100.0, 100.0, 9.0, 9.0])
    tr, es = [], []
    for k in range(n):
        truth = F @ truth
        r = truth[:2]
        z = np.array([np.linalg.norm(r) + rng.normal(0, 2.0),
                      np.arctan2(r[1], r[0]) + rng.normal(0, np.deg2rad(1.5))])
        x = F @ x
        P = F @ P @ F.T + Q
        rr = max(np.hypot(x[0], x[1]), 1e-6)
        h = np.array([rr, np.arctan2(x[1], x[0])])
        H = np.array([[x[0] / rr, x[1] / rr, 0, 0], [-x[1] / rr**2, x[0] / rr**2, 0, 0]])
        nu = z - h
        nu[1] = (nu[1] + np.pi) % (2 * np.pi) - np.pi
        K = P @ H.T @ np.linalg.inv(H @ P @ H.T + R)
        x = x + K @ nu
        P = (np.eye(4) - K @ H) @ P
        tr.append(truth[:2].copy())
        es.append(x[:2].copy())
    tr, es = np.asarray(tr), np.asarray(es)
    fig, ax = plt.subplots(figsize=(6.8, 5.0))
    ax.plot(tr[:, 0], tr[:, 1], color="#9aa3b2", label="truth")
    ax.plot(es[:, 0], es[:, 1], color=COLORS[0], label="EKF")
    ax.plot(0, 0, "s", color=COLORS[2], label="sensor")
    ax.set(xlabel="east [m]", ylabel="north [m]", title="Range-bearing EKF track")
    ax.axis("equal")
    ax.legend(fontsize=8)
    save(fig, "ekf_range_bearing.svg")


def plot_fusion():
    def run(gate):
        rng = np.random.default_rng(5)
        dt, n = 0.02, 2500
        F = np.array([[1, dt, -0.5 * dt * dt], [0, 1, -dt], [0, 0, 1]], dtype=float)
        Q = np.diag([1e-4, 1e-3, 1e-7])
        Hp = np.array([[1.0, 0, 0]])
        Hv = np.array([[0.0, 1.0, 0]])
        Rp, Rv = np.array([[4.0]]), np.array([[0.09]])
        x = np.zeros(3)
        P = np.diag([1.0, 1.0, 0.01])
        p = v = 0.0
        true, est = [], []
        for k in range(n):
            t = k * dt
            a = (15.0 if t < 4 else -3.0 if t < 10 else -2.0 if 25 <= t < 30 else 0.0) - G0
            p = p + v * dt + 0.5 * a * dt * dt
            v = v + a * dt
            am = a + 0.05 + rng.normal(0, 0.05)
            x[0] += x[1] * dt + 0.5 * (am - x[2]) * dt * dt
            x[1] += (am - x[2]) * dt
            P = F @ P @ F.T + Q
            if abs(t * 5 - round(t * 5)) < 1e-9 and not (32 <= t < 38):
                zp = p + rng.normal(0, 2.0) + (40.0 if 20 <= t < 25 else 0.0)
                nu = np.array([zp]) - Hp @ x
                S = Hp @ P @ Hp.T + Rp
                if gate is None or t < 2 or float(nu @ np.linalg.inv(S) @ nu) < gate:
                    K = P @ Hp.T @ np.linalg.inv(S)
                    x = x + K @ nu
                    P = (np.eye(3) - K @ Hp) @ P
                zv = np.array([v + rng.normal(0, 0.3)])
                K = P @ Hv.T @ np.linalg.inv(Hv @ P @ Hv.T + Rv)
                x = x + K @ (zv - Hv @ x)
                P = (np.eye(3) - K @ Hv) @ P
            true.append(p)
            est.append(x[0])
        return np.asarray(true), np.asarray(est)

    true, gated = run(12.0)
    _, ungated = run(None)
    t = np.arange(len(true)) * 0.02
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    ax.plot(t, true, color="#9aa3b2", label="truth")
    ax.plot(t, ungated, color=COLORS[2], lw=1.0, label="ungated")
    ax.plot(t, gated, color=COLORS[0], label="gated")
    ax.axvspan(20, 25, color="#fca5a5", alpha=0.15)
    ax.axvspan(32, 38, color="#cbd5e1", alpha=0.25)
    ax.set(xlabel="time [s]", ylabel="vertical position [m]", title="INS/GNSS fusion with a fault")
    ax.legend(fontsize=8)
    save(fig, "ins_gnss_fusion.svg")


def plot_attitude():
    rng = np.random.default_rng(6)
    dt, n = 0.01, 6000
    omega = np.deg2rad([0.5, 0.2, -0.3])
    bias = np.deg2rad([0.02, -0.01, 0.03])
    q_true = quat_from_euler(np.deg2rad(20), np.deg2rad(-10), np.deg2rad(35))
    q_est = q_true.copy()
    sun = np.array([1.0, 0.2, -0.3])
    sun = sun / np.linalg.norm(sun)
    mag = np.array([0.3, 0.8, 0.2])
    mag = mag / np.linalg.norm(mag)
    err = []
    from nav_core import dcm_to_quat
    for k in range(n):
        q_true = quat_multiply(q_true, quat_from_rotvec(omega * dt))
        q_true = q_true / np.linalg.norm(q_true)
        gyro = omega + bias + rng.normal(0, np.deg2rad(0.05), 3)
        q_est = quat_multiply(q_est, quat_from_rotvec(gyro * dt))
        q_est = q_est / np.linalg.norm(q_est)
        if k % 500 == 0 and k > 0:
            C = quat_to_dcm(q_true)
            q_est = dcm_to_quat(triad(C.T @ sun + rng.normal(0, 0.002, 3),
                                      C.T @ mag + rng.normal(0, 0.002, 3), sun, mag))
        err.append(np.degrees(quat_attitude_error(q_est, q_true)))
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    ax.plot(np.arange(n) * dt, err, color=COLORS[0])
    for k in range(500, n, 500):
        ax.axvline(k * dt, color=COLORS[1], ls=":", lw=1, alpha=0.6)
    ax.set(xlabel="time [s]", ylabel="attitude error [deg]", title="Gyro drift with TRIAD fixes")
    save(fig, "attitude_triad.svg")


if __name__ == "__main__":
    plot_frames()
    plot_error_growth()
    plot_allan()
    plot_ins_drift()
    plot_gnss_dop()
    plot_kalman_1d()
    plot_ekf()
    plot_fusion()
    plot_attitude()
    print("done ->", OUT)
