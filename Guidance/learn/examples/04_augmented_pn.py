"""Module 04 - proportional navigation versus augmented PN."""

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

TARGET_ACC = np.array([0.0, 80.0])


def main() -> None:
    pn = simulate(law="pn", N=2.0, target_pos=(1000.0, 200.0),
                  target_vel=(0.0, 20.0), target_acc=TARGET_ACC,
                  accel_start=2.0, accel_stop=4.0, tmax=60.0)
    apn = simulate(law="apn", N=2.0, target_pos=(1000.0, 200.0),
                   target_vel=(0.0, 20.0), target_acc=TARGET_ACC,
                   accel_start=2.0, accel_stop=4.0, tmax=60.0)

    print(f"PN  miss = {pn.miss:7.2f} m")
    print(f"APN miss = {apn.miss:7.2f} m")

    fig, (ax_path, ax_cmd) = plt.subplots(1, 2, figsize=(9.4, 4.4))
    ax_path.plot(pn.pos[:, 0], pn.pos[:, 1], color="#4f46e5", label="PN")
    ax_path.plot(apn.pos[:, 0], apn.pos[:, 1], color="#0d9488", label="APN")
    ax_path.plot(pn.target_pos[:, 0], pn.target_pos[:, 1], "--", color="#9aa3b2", label="target")
    ax_path.set(xlabel="east [m]", ylabel="north [m]", title="Maneuvering target: PN vs APN")
    ax_path.axis("equal")
    ax_path.grid(alpha=0.3)
    ax_path.legend(fontsize=8)

    ax_cmd.plot(pn.t, np.abs(pn.accel_actual) / 9.81, color="#4f46e5", label="PN")
    ax_cmd.plot(apn.t, np.abs(apn.accel_actual) / 9.81, color="#0d9488", label="APN")
    ax_cmd.set(xlabel="time [s]", ylabel="lateral acceleration [g]", title="Commanded effort")
    ax_cmd.grid(alpha=0.3)
    ax_cmd.legend(fontsize=8)

    path = OUT / "04_augmented_pn.png"
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    print("wrote", path)


if __name__ == "__main__":
    main()
