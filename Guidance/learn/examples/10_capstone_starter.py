"""Module 10 - guided rocket capstone starter.

This is a scaffold, not a solution. It flies a baseline PN engagement with a simple
midcourse leg. The TODO blocks are yours to fill in: shaping, handoff, seeker model,
autopilot limits and the Monte Carlo study.
"""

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

DT = 0.01
SPEED = 200.0
WAYPOINT = np.array([900.0, 650.0])
TARGET_START = np.array([2400.0, 900.0])
TARGET_VEL = np.array([-15.0, 20.0])
TARGET_ACC = np.array([0.0, 12.0])
HANDOFF_RANGE = 900.0


def midcourse(pos, psi, wp):
    """TODO: replace with cross-track control and a carrot.

    Baseline: turn toward the waypoint with a first-order heading response.
    """
    desired = np.arctan2(*(wp - pos)[::-1])
    return wrap_angle(desired - psi) * DT / 0.3


def seeker(r, rng):
    """TODO: add FOV limits, latency and dropouts."""
    lam = np.arctan2(r[1], r[0])
    return lam + rng.normal(0.0, np.deg2rad(0.5))


def main() -> None:
    rng = np.random.default_rng(7)
    pos = np.zeros(2)
    psi = 0.0
    path = [pos.copy()]
    reached_midcourse = False

    while not reached_midcourse:
        pos = pos + SPEED * np.array([np.cos(psi), np.sin(psi)]) * DT
        psi += midcourse(pos, psi, WAYPOINT)
        path.append(pos.copy())
        if np.linalg.norm(WAYPOINT - pos) < 80.0:
            reached_midcourse = True

    path = np.asarray(path)
    print(f"midcourse complete at {pos}, heading {np.degrees(psi):.1f} deg")

    # TODO: shape the handoff so the target is already near the seeker boresight.
    terminal = simulate(rocket_pos=pos, rocket_speed=SPEED, rocket_heading=psi,
                        target_pos=TARGET_START, target_vel=TARGET_VEL,
                        target_acc=TARGET_ACC, law="pn", N=3.5,
                        noise_std=np.deg2rad(0.4), seed=7,
                        tau=0.08, a_max=120.0, tmax=45.0)

    print(f"terminal miss = {terminal.miss:.2f} m at t = {terminal.closest_time:.2f} s")
    print("TODO: replace the baseline with your own guidance, seeker and handoff.")

    fig, ax = plt.subplots(figsize=(7.6, 5.0))
    ax.plot(path[:, 0], path[:, 1], color="#4f46e5", label="midcourse")
    ax.plot(terminal.pos[:, 0], terminal.pos[:, 1], color="#0d9488", label="terminal")
    ax.plot(terminal.target_pos[:, 0], terminal.target_pos[:, 1], "--", color="#d97706",
            label="target")
    ax.plot(WAYPOINT[0], WAYPOINT[1], "s", color="#9aa3b2", label="waypoint")
    ax.set(xlabel="east [m]", ylabel="north [m]", title="Capstone starter: midcourse then PN")
    ax.axis("equal")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    out = OUT / "10_capstone_starter.png"
    fig.tight_layout()
    fig.savefig(out, dpi=140)
    print("wrote", out)


if __name__ == "__main__":
    main()
