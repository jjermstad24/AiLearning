"""Module 01 - line-of-sight geometry for a crossing target."""

from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guidance_core import los_geometry

OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)

RANGES = [500.0, 1000.0, 2000.0]
ROCKET_VEL = np.array([200.0, 0.0])
TARGET_VEL = np.array([0.0, 40.0])


def main() -> None:
    print(f"{'range':>8} {'Vc':>8} {'LOS':>8} {'LOS rate':>10}")
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    for R in RANGES:
        r = np.array([R, 0.0])
        Rm, Vc, lam, lam_dot = los_geometry(r, TARGET_VEL - ROCKET_VEL)
        print(f"{Rm:8.1f} {Vc:8.2f} {np.degrees(lam):8.2f} {lam_dot:10.4f}")

        ax.plot([0, r[0]], [0, r[1]], color="#4f46e5", alpha=0.7)
        ax.annotate(f"R = {Rm:.0f} m\nLOS rate = {lam_dot:.3f} rad/s",
                    (r[0] * 0.55, r[1] * 0.55), fontsize=8, color="#4f46e5")
        ax.plot(r[0], r[1], "o", color="#d97706")

    ax.arrow(0, 0, 300, 0, head_width=25, color="#0d9488", length_includes_head=True)
    ax.text(150, -90, "rocket 200 m/s", color="#0d9488", fontsize=9)
    ax.arrow(1000, 0, 0, 250, head_width=25, color="#d97706", length_includes_head=True)
    ax.text(1030, 120, "target 40 m/s", color="#d97706", fontsize=9)
    ax.set(xlabel="east [m]", ylabel="north [m]", title="LOS rate shrinks as range grows")
    ax.set_xlim(-100, 2200)
    ax.set_ylim(-150, 700)
    ax.grid(alpha=0.3)
    path = OUT / "01_relative_motion.png"
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    print("wrote", path)


if __name__ == "__main__":
    main()
