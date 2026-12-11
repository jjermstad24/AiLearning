"""Regenerate the SVG figures used by the Guidance Lab site."""

from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
from guidance_core import predicted_intercept, simulate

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


def plot_pn_trajectories():
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    for N, color in zip([1.0, 2.0, 3.0, 4.0, 5.0], COLORS):
        res = simulate(law="pn", N=N, target_pos=(1200.0, 600.0),
                       target_vel=(0.0, 40.0), tmax=60.0)
        ax.plot(res.pos[:, 0], res.pos[:, 1], color=color, label=f"$N = {N:.0f}$")
    res = simulate(law="pn", N=3.0, target_pos=(1200.0, 600.0),
                   target_vel=(0.0, 40.0), tmax=60.0)
    ax.plot(res.target_pos[:, 0], res.target_pos[:, 1], "--", color="#9aa3b2", label="target")
    ax.set(xlabel="east [m]", ylabel="north [m]", title="PN trajectories")
    ax.axis("equal")
    ax.legend(fontsize=8)
    save(fig, "pn_trajectories.svg")


def plot_pn_vs_apn():
    tacc = np.array([0.0, 80.0])
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    for law, color, label in [("pn", COLORS[0], "PN (N = 2)"), ("apn", COLORS[1], "APN (N = 2)")]:
        res = simulate(law=law, N=2.0, target_pos=(1000.0, 200.0),
                       target_vel=(0.0, 20.0), target_acc=tacc,
                       accel_start=2.0, accel_stop=4.0, tmax=60.0)
        ax.plot(res.pos[:, 0], res.pos[:, 1], color=color, label=label)
    ax.plot(res.target_pos[:, 0], res.target_pos[:, 1], "--", color="#9aa3b2", label="target")
    ax.set(xlabel="east [m]", ylabel="north [m]", title="Maneuvering target: PN vs APN")
    ax.axis("equal")
    ax.legend(fontsize=8)
    save(fig, "pn_vs_apn.svg")


def plot_waypoint_path():
    waypoints = [np.array([800.0, 200.0]), np.array([1600.0, 900.0]), np.array([2600.0, 900.0])]
    speed, dt, carrot = 120.0, 0.02, 250.0
    pos, psi = np.array([0.0, 0.0]), 0.0
    path = [pos.copy()]
    start = np.array([0.0, 0.0])
    for wp in waypoints:
        seg = wp - start
        length = float(np.linalg.norm(seg))
        tangent = seg / length
        for _ in range(int(length / (speed * dt)) + 200):
            rel = pos - start
            along = float(np.dot(rel, tangent))
            cdist = min(max(along + carrot, 0.0), length)
            carrot_pt = start + tangent * cdist
            desired = np.arctan2(*(carrot_pt - pos)[::-1])
            desired_err = np.arctan2(np.sin(desired - psi), np.cos(desired - psi))
            psi += desired_err * dt / 0.25
            pos = pos + speed * np.array([np.cos(psi), np.sin(psi)]) * dt
            path.append(pos.copy())
            if along >= length - 60.0:
                break
        start = wp
    path = np.asarray(path)
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    ax.plot(path[:, 0], path[:, 1], color=COLORS[0], label="flown")
    pts = np.vstack([[0.0, 0.0], waypoints])
    ax.plot(pts[:, 0], pts[:, 1], "--", color="#9aa3b2", label="planned")
    for wp in waypoints:
        ax.plot(wp[0], wp[1], "s", color=COLORS[2])
    ax.set(xlabel="east [m]", ylabel="north [m]", title="Waypoint following with a carrot")
    ax.axis("equal")
    ax.legend(fontsize=8)
    save(fig, "waypoint_path.svg")


def plot_zem_guidance():
    tacc = np.array([0.0, 40.0])
    pn = simulate(law="pn", N=3.5, target_pos=(1400.0, 300.0),
                  target_vel=(0.0, 20.0), target_acc=tacc,
                  accel_start=2.0, accel_stop=5.0, tmax=60.0)
    zem = simulate(law="zem", target_pos=(1400.0, 300.0),
                   target_vel=(0.0, 20.0), target_acc=tacc,
                   accel_start=2.0, accel_stop=5.0, tmax=60.0)
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    ax.plot(pn.t, np.abs(pn.accel_actual) / 9.81, color=COLORS[0], label="PN")
    ax.plot(zem.t, np.abs(zem.accel_actual) / 9.81, color=COLORS[1], label="ZEM")
    ax.set(xlabel="time [s]", ylabel="lateral acceleration [g]", title="Predictive guidance spends effort earlier")
    ax.legend(fontsize=8)
    save(fig, "zem_guidance.svg")


def plot_intercept_point():
    r0 = np.array([0.0, 0.0])
    tp = np.array([1500.0, 700.0])
    tv = np.array([-20.0, 25.0])
    pip, tgo = predicted_intercept(r0, 220.0, tp, tv)
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    ax.plot([r0[0], pip[0]], [r0[1], pip[1]], "--", color=COLORS[0], label="rocket path")
    ax.plot([tp[0], pip[0]], [tp[1], pip[1]], ":", color=COLORS[2], label="target path")
    ax.plot(tp[0], tp[1], "s", color=COLORS[2], label="target now")
    ax.plot(pip[0], pip[1], "*", ms=14, color=COLORS[1], label="intercept point")
    ax.set(xlabel="east [m]", ylabel="north [m]", title=f"Predicted intercept ($t_{{go}} = {tgo:.1f}$ s)")
    ax.axis("equal")
    ax.legend(fontsize=8)
    save(fig, "intercept_point.svg")


def plot_terminal_seeker():
    rng = np.random.default_rng(2)
    t = np.linspace(0, 8, 800)
    true_rate = 0.02 + 0.5 / (1.0 + np.exp(-(t - 6.5) * 3.0))
    raw = true_rate + rng.normal(0, 0.12, t.size)
    est = np.zeros_like(t)
    est[0] = raw[0]
    alpha = 0.12
    for k in range(1, t.size):
        est[k] = est[k - 1] + alpha * (raw[k] - est[k - 1])
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    ax.plot(t, raw, color=COLORS[0], alpha=0.35, lw=1.0, label="raw difference")
    ax.plot(t, est, color=COLORS[1], label="filtered")
    ax.plot(t, true_rate, "--", color="#9aa3b2", label="truth")
    ax.set(xlabel="time [s]", ylabel="LOS rate [rad/s]", title="Filtering the endgame LOS rate")
    ax.legend(fontsize=8)
    save(fig, "terminal_seeker.svg")


def plot_monte_carlo():
    rng = np.random.default_rng(11)
    ns = [2.0, 3.0, 4.0, 5.0]
    data = {}
    for N in ns:
        misses = []
        for i in range(80):
            heading = rng.normal(np.deg2rad(8.0), np.deg2rad(1.5))
            tvel = np.array([rng.normal(0.0, 3.0), rng.normal(40.0, 3.0)])
            res = simulate(rocket_heading=heading, target_pos=(1400.0, 600.0),
                           target_vel=tvel, law="pn", N=N,
                           noise_std=np.deg2rad(0.5), seed=100 + i, tmax=60.0)
            misses.append(res.miss)
        data[N] = np.asarray(misses)
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    ax.plot(ns, [np.mean(data[N]) for N in ns], "o-", color=COLORS[0], label="mean")
    ax.plot(ns, [np.percentile(data[N], 95) for N in ns], "s-", color=COLORS[2], label="95th percentile")
    ax.set(xlabel="navigation constant N", ylabel="miss [m]", title="Monte Carlo: design to the tail")
    ax.legend(fontsize=8)
    save(fig, "monte_carlo_miss.svg")


if __name__ == "__main__":
    plot_pn_trajectories()
    plot_pn_vs_apn()
    plot_waypoint_path()
    plot_zem_guidance()
    plot_intercept_point()
    plot_terminal_seeker()
    plot_monte_carlo()
    print("done ->", OUT)
