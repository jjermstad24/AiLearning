"""Module 03 - sweep the proportional-navigation constant."""

from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guidance_core import simulate

OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)

NS = [1.0, 2.0, 3.0, 4.0, 5.0]
COLORS = ["#4f46e5", "#0d9488", "#d97706", "#db2777", "#2563eb"]


def main() -> None:
    fig, (ax_path, ax_miss) = plt.subplots(1, 2, figsize=(9.4, 4.4))
    misses = []

    print(f"{'N':>4} {'miss [m]':>10} {'peak a [g]':>12} {'flight [s]':>11}")
    for N, color in zip(NS, COLORS):
        res = simulate(law="pn", N=N, target_pos=(1200.0, 600.0),
                       target_vel=(0.0, 40.0), tmax=60.0)
        misses.append(res.miss)
        peak_g = np.max(np.abs(res.accel_actual)) / 9.81
        print(f"{N:4.1f} {res.miss:10.2f} {peak_g:12.2f} {res.closest_time:11.2f}")
        ax_path.plot(res.pos[:, 0], res.pos[:, 1], color=color, label=f"N = {N:.0f}")

    ax_path.plot(res.target_pos[:, 0], res.target_pos[:, 1], "--", color="#9aa3b2", label="target")
    ax_path.set(xlabel="east [m]", ylabel="north [m]", title="PN trajectories")
    ax_path.axis("equal")
    ax_path.grid(alpha=0.3)
    ax_path.legend(fontsize=8)

    ax_miss.plot(NS, misses, "o-", color="#4f46e5")
    ax_miss.set(xlabel="navigation constant N", ylabel="miss distance [m]",
                title="Miss distance versus N")
    ax_miss.grid(alpha=0.3)

    path = OUT / "03_proportional_navigation.png"
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    print("wrote", path)


if __name__ == "__main__":
    main()
