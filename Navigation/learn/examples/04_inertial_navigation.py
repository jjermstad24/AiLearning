"""Module 04 - strapdown inertial navigation and bias-driven drift."""

from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nav_core import G0

OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)


def accel_profile(t):
    return 18.0 if t < 3.0 else 0.0


def main() -> None:
    dt, n = 0.01, 6000
    t = np.arange(n) * dt
    p_true = v_true = 0.0
    truth_p = []
    for k in range(n):
        a = accel_profile(t[k]) - G0
        p_true = p_true + v_true * dt + 0.5 * a * dt * dt
        v_true = v_true + a * dt
        truth_p.append(p_true)
    truth_p = np.asarray(truth_p)

    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    print(f"{'accel bias':>12} {'final error':>13} {'peak error':>12}")
    for bias, color in [(0.001, "#4f46e5"), (0.01, "#0d9488"), (0.1, "#d97706")]:
        p = v = 0.0
        est_p = []
        for k in range(n):
            specific_force = accel_profile(t[k]) + bias
            a_est = specific_force - G0
            p = p + v * dt + 0.5 * a_est * dt * dt
            v = v + a_est * dt
            est_p.append(p)
        est_p = np.asarray(est_p)
        err = est_p - truth_p
        print(f"{bias:12.3f} {err[-1]:13.2f} {np.max(np.abs(err)):12.2f}")
        ax.plot(t, err, color=color, label=f"bias = {bias} m/s$^2$")

    ax.set(xlabel="time [s]", ylabel="vertical position error [m]",
           title="Unaided inertial drift from accelerometer bias")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    path = OUT / "04_inertial_navigation.png"
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    print("wrote", path)


if __name__ == "__main__":
    main()
