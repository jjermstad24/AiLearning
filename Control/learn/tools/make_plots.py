"""Regenerate the SVG figures used by the Controls Lab site.

Run from the repo root with:
    uv run python learn/tools/make_plots.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import control as ct

OUT = Path(__file__).resolve().parents[1] / "assets" / "plots"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams.update(
    {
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
    }
)

COLORS = ["#4f46e5", "#0d9488", "#d97706", "#db2777", "#2563eb", "#65a30d"]


def save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / name, format="svg", bbox_inches="tight")
    plt.close(fig)
    print("wrote", name)


def plot_first_order_step():
    t = np.linspace(0, 6, 500)
    fig, ax = plt.subplots(figsize=(7.2, 4))
    for i, tau in enumerate([0.5, 1.0, 2.0]):
        sys = ct.tf([1], [tau, 1])
        resp = ct.step_response(sys, T=t)
        ax.plot(resp.time, resp.outputs, color=COLORS[i], label=f"$\\tau = {tau}$ s")
    ax.axhline(1.0, color="#9aa3b2", ls="--", lw=1)
    ax.axhline(0.632, color="#c3c9d4", ls=":", lw=1)
    ax.set(xlabel="time [s]", ylabel="output", title="First-order step response")
    ax.legend(loc="lower right")
    save(fig, "first_order_step.svg")


def plot_second_order_damping():
    t = np.linspace(0, 12, 900)
    wn = 1.0
    fig, ax = plt.subplots(figsize=(7.2, 4))
    for i, zeta in enumerate([0.1, 0.3, 0.7, 1.0]):
        sys = ct.tf([wn**2], [1, 2 * zeta * wn, wn**2])
        resp = ct.step_response(sys, T=t)
        ax.plot(resp.time, resp.outputs, color=COLORS[i], label=f"$\\zeta = {zeta}$")
    ax.axhline(1.0, color="#9aa3b2", ls="--", lw=1)
    ax.set(xlabel="time [s]", ylabel="output", title="Second-order step response ($\\omega_n = 1$ rad/s)")
    ax.set_ylim(-0.3, 2.0)
    ax.legend(loc="upper right", ncol=2)
    save(fig, "second_order_damping.svg")


def plot_pid_pi_step():
    t = np.linspace(0, 8, 600)
    plant = ct.tf([1], [1, 1])
    cases = [
        ("P only,  $K_p = 5$", ct.tf([5], [1])),
        ("PI,  $K_p = 5,\\ K_i = 5$", ct.tf([5, 5], [1, 0])),
    ]
    fig, ax = plt.subplots(figsize=(7.2, 4))
    for i, (label, comp) in enumerate(cases):
        closed = ct.feedback(comp * plant, 1)
        resp = ct.step_response(closed, T=t)
        ax.plot(resp.time, resp.outputs, color=COLORS[i], label=label)
    ax.axhline(1.0, color="#9aa3b2", ls="--", lw=1, label="reference")
    ax.set(xlabel="time [s]", ylabel="output", title="Why integral action removes steady-state error")
    ax.legend(loc="lower right")
    save(fig, "pid_pi_step.svg")


def plot_bode_margins():
    s = ct.tf("s")
    G = 2 / (s * (s + 1) * (s + 2))
    omega = np.logspace(-2, 2, 900)
    resp = ct.frequency_response(G, omega=omega)
    mag_db = 20 * np.log10(np.asarray(resp.magnitude))
    phase = np.degrees(np.unwrap(np.angle(np.asarray(resp.complex))))

    gm, pm, wg, wp = ct.margin(G)
    gm_db = 20 * np.log10(gm)

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7.4, 5.4), sharex=True)
    ax1.semilogx(omega, mag_db, color=COLORS[0])
    ax1.axhline(0, color="#9aa3b2", ls="--", lw=1)
    ax2.semilogx(omega, phase, color=COLORS[1])
    ax2.axhline(-180, color="#9aa3b2", ls="--", lw=1)

    if np.isfinite(wp):
        ax1.axvline(wp, color=COLORS[2], ls=":", lw=1.2)
        ax2.axvline(wp, color=COLORS[2], ls=":", lw=1.2)
        ax2.plot([wp], [-180 + pm], "o", color=COLORS[2], ms=6)
        ax2.annotate(f"PM = {pm:.1f}°", (wp, -180 + pm), textcoords="offset points",
                     xytext=(8, 10), color=COLORS[2], fontsize=9)
    if np.isfinite(wg):
        ax1.axvline(wg, color=COLORS[3], ls=":", lw=1.2)
        ax2.axvline(wg, color=COLORS[3], ls=":", lw=1.2)
        ax1.plot([wg], [-gm_db], "o", color=COLORS[3], ms=6)
        ax1.annotate(f"GM = {gm_db:.1f} dB", (wg, -gm_db), textcoords="offset points",
                     xytext=(8, 8), color=COLORS[3], fontsize=9)

    ax1.set_ylabel("magnitude [dB]")
    ax1.set_title("Bode plot of $G(s) = \\dfrac{2}{s(s+1)(s+2)}$")
    ax2.set_ylabel("phase [deg]")
    ax2.set_xlabel("frequency [rad/s]")
    save(fig, "bode_margins.svg")


def plot_root_locus():
    s = ct.tf("s")
    G = 1 / (s * (s + 1) * (s + 2))
    fig, ax = plt.subplots(figsize=(6.4, 5.2))
    try:
        ct.root_locus(G, ax=ax)
    except TypeError:
        ct.root_locus(G)
        ax = plt.gca()
    ax.set_title("Root locus of $G(s) = \\dfrac{1}{s(s+1)(s+2)}$")
    ax.set_xlabel("real axis")
    ax.set_ylabel("imaginary axis")
    save(fig, "root_locus.svg")


def plot_satellite_pd():
    J = 0.05
    wn, zeta = 1.5, 0.7
    kp = J * wn**2
    kd = J * 2 * zeta * wn
    s = ct.tf("s")
    plant = 1 / (J * s**2)
    C = kp + kd * s
    closed = ct.feedback(C * plant, 1)
    t = np.linspace(0, 10, 800)
    resp = ct.step_response(closed, T=t)
    fig, ax = plt.subplots(figsize=(7.2, 4))
    ax.plot(resp.time, resp.outputs, color=COLORS[0], label="attitude $\\theta(t)$")
    ax.axhline(1.0, color="#9aa3b2", ls="--", lw=1, label="commanded angle")
    ax.set(xlabel="time [s]", ylabel="angle [rad]", title="PD attitude control of a 1-axis satellite")
    ax.legend(loc="lower right")
    save(fig, "satellite_pd.svg")


def plot_kalman():
    rng = np.random.default_rng(7)
    dt = 0.02
    T = 12.0
    n = int(T / dt)
    J = 0.05
    A = np.array([[0.0, 1.0], [0.0, 0.0]])
    B = np.array([[0.0], [1.0 / J]])
    Ad = np.eye(2) + A * dt
    Bd = B * dt

    Q = np.diag([1e-6, 4e-5])
    R = np.diag([2e-3, 4e-4])
    H = np.eye(2)

    x_true = np.array([0.8, 0.0])
    x_hat = np.array([0.0, 0.0])
    P = np.diag([1.0, 1.0])

    u = 0.01 * np.sin(0.4 * np.arange(n) * dt)
    truth, est, sig = [], [], []
    for k in range(n):
        w = rng.multivariate_normal([0, 0], Q)
        x_true = Ad @ x_true + Bd.flatten() * u[k] + w
        z = H @ x_true + rng.multivariate_normal([0, 0], R)

        x_pred = Ad @ x_hat + Bd.flatten() * u[k]
        P_pred = Ad @ P @ Ad.T + Q
        S = H @ P_pred @ H.T + R
        K = P_pred @ H.T @ np.linalg.inv(S)
        x_hat = x_pred + K @ (z - H @ x_pred)
        P = (np.eye(2) - K @ H) @ P_pred

        truth.append(x_true.copy())
        est.append(x_hat.copy())
        sig.append(np.sqrt(np.diag(P)))

    truth = np.array(truth)
    est = np.array(est)
    sig = np.array(sig)
    t = np.arange(n) * dt

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7.4, 5.6), sharex=True)
    ax1.plot(t, truth[:, 0], color="#9aa3b2", lw=1.2, label="true angle")
    ax1.plot(t, est[:, 0], color=COLORS[0], lw=1.8, label="KF estimate")
    ax1.fill_between(t, est[:, 0] - 2 * sig[:, 0], est[:, 0] + 2 * sig[:, 0],
                     color=COLORS[0], alpha=0.15, label="$\\pm 2\\sigma$")
    ax1.set_ylabel("angle [rad]")
    ax1.set_title("Kalman filter: gyro + angle measurements")
    ax1.legend(loc="upper right", ncol=3, fontsize=8)

    ax2.plot(t, truth[:, 1], color="#9aa3b2", lw=1.2, label="true rate")
    ax2.plot(t, est[:, 1], color=COLORS[1], lw=1.8, label="KF estimate")
    ax2.fill_between(t, est[:, 1] - 2 * sig[:, 1], est[:, 1] + 2 * sig[:, 1],
                     color=COLORS[1], alpha=0.15, label="$\\pm 2\\sigma$")
    ax2.set_xlabel("time [s]")
    ax2.set_ylabel("rate [rad/s]")
    ax2.legend(loc="upper right", ncol=3, fontsize=8)
    save(fig, "satellite_kalman.svg")


def plot_lqr_vs_pd():
    s = ct.tf("s")
    J = 0.05
    plant = 1 / (J * s**2)
    t = np.linspace(0, 10, 800)

    wn, zeta = 1.2, 0.8
    kp = J * wn**2
    kd = J * 2 * zeta * wn
    closed_pd = ct.feedback((kp + kd * s) * plant, 1)
    r_pd = ct.step_response(closed_pd, T=t)

    A = np.array([[0.0, 1.0], [0.0, 0.0]])
    B = np.array([[0.0], [1.0 / J]])
    C = np.array([[1.0, 0.0]])
    K, _, _ = ct.lqr(A, B, np.diag([20.0, 2.0]), np.array([[1.0]]))
    Acl = A - B @ K
    nbar = 1.0 / np.asarray(ct.dcgain(ct.ss(Acl, B, C, 0))).item()
    lqr_closed = ct.ss(Acl, B * nbar, C, 0)
    r_lqr = ct.step_response(lqr_closed, T=t)

    fig, ax = plt.subplots(figsize=(7.2, 4))
    ax.plot(r_pd.time, r_pd.outputs, color=COLORS[0], label="PD / pole placement")
    ax.plot(r_lqr.time, r_lqr.outputs, color=COLORS[1], label="LQR ($Q=\\mathrm{diag}(20,2),\\ R=1$)")
    ax.axhline(1.0, color="#9aa3b2", ls="--", lw=1)
    ax.set(xlabel="time [s]", ylabel="angle [rad]", title="PD vs LQR step response, 1-axis attitude")
    ax.legend(loc="lower right")
    save(fig, "lqr_vs_pd.svg")


if __name__ == "__main__":
    plot_first_order_step()
    plot_second_order_damping()
    plot_pid_pi_step()
    plot_bode_margins()
    plot_root_locus()
    plot_satellite_pd()
    plot_kalman()
    plot_lqr_vs_pd()
    print("done ->", OUT)
