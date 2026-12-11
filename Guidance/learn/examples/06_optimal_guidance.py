"""Module 06 - zero-effort-miss guidance versus proportional navigation."""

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

TARGET_ACC = np.array([0.0, 40.0])


def main() -> None:
    pn = simulate(law="pn", N=3.5, target_pos=(1400.0, 300.0),
                  target_vel=(0.0, 20.0), target_acc=TARGET_ACC,
                  accel_start=2.0, accel_stop=5.0, tmax=60.0)
    zem = simulate(law="zem", target_pos=(1400.0, 300.0),
                   target_vel=(0.0, 20.0), target_acc=TARGET_ACC,
                   accel_start=2.0, accel_stop=5.0, tmax=60.0)

    print(f"PN  miss = {pn.miss:7.2f} m at t = {pn.closest_time:5.2f} s")
    print(f"ZEM miss = {zem.miss:7.2f} m at t = {zem.closest_time:5.2f} s")

    fig, (ax_path, ax_cmd) = plt.subplots(1, 2, figsize=(9.4, 4.4))
    ax_path.plot(pn.pos[:, 0], pn.pos[:, 1], color="#4f46e5", label="PN (N = 3.5)")
    ax_path.plot(zem.pos[:, 0], zem.pos[:, 1], color="#0d9488", label="ZEM")
    ax_path.plot(pn.target_pos[:, 0], pn.target_pos[:, 1], "--", color="#9aa3b2", label="target")
    ax_path.set(xlabel="east [m]", ylabel="north [m]", title="Predictive vs reactive guidance")
    ax_path.axis("equal")
    ax_path.grid(alpha=0.3)
    ax_path.legend(fontsize=8)

    ax_cmd.plot(pn.t, np.abs(pn.accel_actual) / 9.81, color="#4f46e5", label="PN")
    ax_cmd.plot(zem.t, np.abs(zem.accel_actual) / 9.81, color="#0d9488", label="ZEM")
    ax_cmd.set(xlabel="time [s]", ylabel="lateral acceleration [g]", title="Command history")
    ax_cmd.grid(alpha=0.3)
    ax_cmd.legend(fontsize=8)

    path = OUT / "06_optimal_guidance.png"
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    print("wrote", path)


if __name__ == "__main__":
    main()
