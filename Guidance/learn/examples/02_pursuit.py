"""Module 02 - pure pursuit, fixed-lead pursuit and a collision course."""

from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guidance_core import predicted_intercept, simulate, wrap_angle

OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)

START = np.array([0.0, 0.0])
TARGET = np.array([1200.0, 600.0])
TVEL = np.array([0.0, 40.0])
SPEED = 200.0


def main() -> None:
    pip, tgo = predicted_intercept(START, SPEED, TARGET, TVEL)
    lead_heading = np.arctan2(*(pip - START)[::-1])

    pure = simulate(rocket_pos=START, rocket_speed=SPEED, rocket_heading=0.0,
                    target_pos=TARGET, target_vel=TVEL, law="pursuit", tmax=60.0)
    deviated = simulate(rocket_pos=START, rocket_speed=SPEED, rocket_heading=0.0,
                        target_pos=TARGET, target_vel=TVEL, law="deviated",
                        lead=np.deg2rad(10.0), tmax=60.0)
    lead = simulate(rocket_pos=START, rocket_speed=SPEED, rocket_heading=lead_heading,
                    target_pos=TARGET, target_vel=TVEL, law="none", tmax=60.0)

    for name, res in [("pure pursuit", pure), ("deviated 10 deg", deviated),
                      ("collision course", lead)]:
        print(f"{name:>18}: miss = {res.miss:7.2f} m at t = {res.closest_time:5.2f} s")

    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    for name, res, color in [("pure pursuit", pure, "#4f46e5"),
                             ("deviated 10 deg", deviated, "#d97706"),
                             ("collision course", lead, "#0d9488")]:
        ax.plot(res.pos[:, 0], res.pos[:, 1], color=color, label=name)
    ax.plot(pure.target_pos[:, 0], pure.target_pos[:, 1], "--", color="#9aa3b2", label="target")
    ax.set(xlabel="east [m]", ylabel="north [m]", title="Three pursuit laws against one crossing target")
    ax.axis("equal")
    ax.grid(alpha=0.3)
    ax.legend()
    path = OUT / "02_pursuit.png"
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    print("wrote", path)


if __name__ == "__main__":
    main()
