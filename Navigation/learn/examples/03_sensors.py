"""Module 03 - sensor noise, bias and an Allan deviation curve."""

from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)


def allan_deviation(data, dt, max_clusters=60):
    data = np.asarray(data, dtype=float)
    taus, adev = [], []
    for m in np.unique(np.logspace(0, np.log10(len(data) // 8), max_clusters).astype(int)):
        n = len(data) // m
        if n < 2:
            continue
        means = data[: n * m].reshape(n, m).mean(axis=1)
        taus.append(m * dt)
        adev.append(np.sqrt(0.5 * np.mean(np.diff(means) ** 2)))
    return np.asarray(taus), np.asarray(adev)


def main() -> None:
    rng = np.random.default_rng(21)
    dt = 0.01
    n = 120_000
    t = np.arange(n) * dt

    bias = 0.02
    white = rng.normal(0.0, 0.05, n)
    walk = np.cumsum(rng.normal(0.0, 1e-5, n))
    gyro = bias + walk + white

    print(f"static mean estimate = {np.mean(gyro):.4f} deg/s (true bias {bias:.4f})")
    print(f"single-sample std   = {np.std(gyro):.4f} deg/s")
    print(f"averaged std (1 s)  = {np.std(gyro[:12000].reshape(-1, 100).mean(axis=1)):.5f} deg/s")

    taus, adev = allan_deviation(gyro, dt)
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    ax.loglog(taus, adev, "o-", ms=3, color="#4f46e5")
    ax.set(xlabel="averaging time [s]", ylabel="Allan deviation [deg/s]",
           title="Simulated gyro Allan deviation")
    ax.grid(alpha=0.3, which="both")
    path = OUT / "03_sensors.png"
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    print("wrote", path)


if __name__ == "__main__":
    main()
