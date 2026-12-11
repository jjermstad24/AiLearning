"""Module 05 - a least-squares GNSS position fix and DOP."""

from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)

TRUE = np.array([1000.0, 2000.0, 500.0])
CLOCK_BIAS = 250.0
SAT_POS = np.array([
    [20e6, 10e6, 15e6],
    [-15e6, 18e6, 12e6],
    [10e6, -20e6, 14e6],
    [-18e6, -12e6, 16e6],
    [15e6, 15e6, -10e6],
    [-12e6, -18e6, -8e6],
])


def main() -> None:
    rng = np.random.default_rng(8)
    ranges = np.linalg.norm(SAT_POS - TRUE, axis=1) + CLOCK_BIAS
    rho = ranges + rng.normal(0.0, 2.0, SAT_POS.shape[0])

    x = np.zeros(4)
    for _ in range(20):
        d = SAT_POS - x[:3]
        r = np.linalg.norm(d, axis=1)
        h = np.column_stack([-d / r[:, None], np.ones(len(r))])
        residual = rho - (r + x[3])
        dx = np.linalg.lstsq(h, residual, rcond=None)[0]
        x = x + dx
        if np.linalg.norm(dx[:3]) < 1e-4:
            break

    d = SAT_POS - x[:3]
    r = np.linalg.norm(d, axis=1)
    h = np.column_stack([-d / r[:, None], np.ones(len(r))])
    cov = np.linalg.inv(h.T @ h) * 4.0
    print(f"position fix   = {np.round(x[:3], 2)} m")
    print(f"position error = {np.linalg.norm(x[:3] - TRUE):.2f} m")
    print(f"clock bias     = {x[3]:.2f} m")
    print(f"PDOP           = {np.sqrt(np.trace(cov[:3, :3])):.3f}")

    fig, ax = plt.subplots(figsize=(6.8, 5.2))
    dirs = (SAT_POS - TRUE)[:, :2]
    dirs = dirs / np.linalg.norm(dirs, axis=1)[:, None]
    ax.scatter(dirs[:, 0], dirs[:, 1], color="#4f46e5", label="satellite direction")
    ax.plot([-1, 1], [0, 0], color="#d0d5e0", lw=1)
    ax.plot([0, 0], [-1, 1], color="#d0d5e0", lw=1)
    theta = np.linspace(0, 2 * np.pi, 200)
    vals, vecs = np.linalg.eigh(cov[:2, :2])
    scale = 500.0
    ellipse = (vecs @ np.diag(np.sqrt(vals)) @ np.vstack([np.cos(theta), np.sin(theta)])).T
    ax.plot(ellipse[:, 0] * scale, ellipse[:, 1] * scale, color="#0d9488",
            label="1$\\sigma$ error ellipse (x500)")
    ax.set(xlim=(-1.2, 1.2), ylim=(-1.2, 1.2), aspect="equal",
           xlabel="east direction", ylabel="north direction",
           title="Satellite geometry and the error ellipse")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    path = OUT / "05_gnss.png"
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    print("wrote", path)


if __name__ == "__main__":
    main()
