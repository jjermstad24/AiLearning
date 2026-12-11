"""Module 09 - Monte Carlo dispersion study for PN."""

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

TRIALS = 200
NS = [2.0, 3.0, 4.0, 5.0]


def run_trial(N, seed):
    rng = np.random.default_rng(seed)
    heading = rng.normal(np.deg2rad(8.0), np.deg2rad(1.5))
    tvel = np.array([rng.normal(0.0, 3.0), rng.normal(40.0, 3.0)])
    tacc = np.array([rng.normal(0.0, 5.0), rng.normal(0.0, 5.0)])
    res = simulate(rocket_heading=heading, target_pos=(1400.0, 600.0),
                   target_vel=tvel, target_acc=tacc, law="pn", N=N,
                   noise_std=np.deg2rad(0.5), seed=seed, tmax=60.0)
    return res.miss


def main() -> None:
    results = {}
    for N in NS:
        misses = [run_trial(N, 1000 + 17 * i + int(N)) for i in range(TRIALS)]
        results[N] = np.asarray(misses)
        print(f"N = {N:.0f}: mean {np.mean(misses):6.2f} m, "
              f"95th {np.percentile(misses, 95):6.2f} m, max {np.max(misses):6.2f} m")

    fig, (ax_hist, ax_tail) = plt.subplots(1, 2, figsize=(9.4, 4.4))
    for N, color in zip(NS, ["#4f46e5", "#0d9488", "#d97706", "#db2777"]):
        ax_hist.hist(results[N], bins=30, alpha=0.45, color=color, label=f"N = {N:.0f}")
    ax_hist.set(xlabel="miss distance [m]", ylabel="trials", title="Miss-distance distributions")
    ax_hist.grid(alpha=0.3)
    ax_hist.legend(fontsize=8)

    means = [np.mean(results[N]) for N in NS]
    tails = [np.percentile(results[N], 95) for N in NS]
    ax_tail.plot(NS, means, "o-", color="#4f46e5", label="mean")
    ax_tail.plot(NS, tails, "s-", color="#d97706", label="95th percentile")
    ax_tail.set(xlabel="navigation constant N", ylabel="miss [m]", title="Design to the tail")
    ax_tail.grid(alpha=0.3)
    ax_tail.legend(fontsize=8)

    path = OUT / "09_monte_carlo.png"
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    print("wrote", path)


if __name__ == "__main__":
    main()
