"""Module 00 - environment check for the Guidance Lab."""

from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import scipy
import control as ct

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guidance_core import simulate

OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)


def main() -> None:
    print("numpy      ", np.__version__)
    print("scipy      ", scipy.__version__)
    print("matplotlib ", matplotlib.__version__)
    print("control    ", ct.__version__)
    print("python     ", sys.version.split()[0])

    result = simulate(law="pn", N=3.0, tmax=40.0)
    print(f"\nPN intercept: miss = {result.miss:.2f} m at t = {result.closest_time:.2f} s")

    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    ax.plot(result.pos[:, 0], result.pos[:, 1], label="rocket")
    ax.plot(result.target_pos[:, 0], result.target_pos[:, 1], label="target")
    ax.plot(result.pos[0, 0], result.pos[0, 1], "o", color="#0d9488")
    ax.plot(result.target_pos[0, 0], result.target_pos[0, 1], "s", color="#d97706")
    ax.set(xlabel="east [m]", ylabel="north [m]", title="First intercept: PN with N = 3")
    ax.axis("equal")
    ax.grid(alpha=0.3)
    ax.legend()
    path = OUT / "00_environment_check.png"
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    print("wrote", path)


if __name__ == "__main__":
    main()
