"""Module 05 - waypoint following with cross-track error and a terminal handoff."""

from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guidance_core import simulate, wrap_angle

OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)

WAYPOINTS = [np.array([800.0, 200.0]), np.array([1600.0, 900.0]), np.array([2600.0, 900.0])]
SPEED = 120.0
DT = 0.02
CARROT = 250.0
K_CROSS = 0.004


def main() -> None:
    pos = np.array([0.0, 0.0])
    psi = 0.0
    tgo_path, path, cross_hist = [], [], []
    target = np.array([3000.0, 600.0])
    tvel = np.array([-10.0, 20.0])
    seg_start = np.array([0.0, 0.0])

    for wp in WAYPOINTS:
        seg = wp - seg_start
        length = float(np.linalg.norm(seg))
        tangent = seg / length
        for _ in range(int(length / (SPEED * DT)) + 200):
            rel = pos - seg_start
            along = float(np.dot(rel, tangent))
            cross = float(tangent[0] * rel[1] - tangent[1] * rel[0])
            carrot_dist = min(max(along + CARROT, 0.0), length)
            carrot = seg_start + tangent * carrot_dist
            desired = np.arctan2(*(carrot - pos)[::-1])
            psi += wrap_angle(desired - psi) * DT / 0.25
            pos = pos + SPEED * np.array([np.cos(psi), np.sin(psi)]) * DT
            tgo_path.append(len(tgo_path) * DT)
            path.append(pos.copy())
            cross_hist.append(cross)
            if along >= length - 60.0:
                break
        seg_start = wp

    terminal = simulate(rocket_pos=pos, rocket_speed=SPEED, rocket_heading=psi,
                        target_pos=target, target_vel=tvel, law="pn", N=3.5,
                        tmax=40.0)
    path = np.asarray(path)
    print(f"waypoint path: {len(path)} steps, terminal miss = {terminal.miss:.2f} m")

    fig, (ax_path, ax_ct) = plt.subplots(1, 2, figsize=(9.4, 4.4))
    ax_path.plot(path[:, 0], path[:, 1], color="#4f46e5", label="midcourse")
    ax_path.plot(terminal.pos[:, 0], terminal.pos[:, 1], color="#0d9488", label="terminal PN")
    ax_path.plot(terminal.target_pos[:, 0], terminal.target_pos[:, 1], "--", color="#d97706",
                 label="target")
    for wp in WAYPOINTS:
        ax_path.plot(wp[0], wp[1], "s", color="#9aa3b2")
    ax_path.set(xlabel="east [m]", ylabel="north [m]", title="Waypoints then homing")
    ax_path.axis("equal")
    ax_path.grid(alpha=0.3)
    ax_path.legend(fontsize=8)

    ax_ct.plot(tgo_path, cross_hist, color="#4f46e5")
    ax_ct.axhline(0.0, color="#9aa3b2", ls="--", lw=1)
    ax_ct.set(xlabel="time [s]", ylabel="cross-track error [m]", title="Cross-track error")
    ax_ct.grid(alpha=0.3)

    path_out = OUT / "05_waypoints.png"
    fig.tight_layout()
    fig.savefig(path_out, dpi=140)
    print("wrote", path_out)


if __name__ == "__main__":
    main()
