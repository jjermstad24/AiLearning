"""Module 01 — first-order step response and the meaning of tau.

Run from the repository root:
    uv run python learn/examples/01_first_order_step.py

Figures are written to learn/examples/output/.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import control as ct

OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)

TAUS = [0.5, 1.0, 2.0]
K = 1.0


def main() -> None:
    t = np.linspace(0, 12, 1200)
    fig, ax = plt.subplots(figsize=(7.2, 4))

    print(f"{'tau':>6}  {'63.2% time':>10}  {'2% settle':>10}  {'final':>8}")
    for tau in TAUS:
        sys = ct.tf([K], [tau, 1])
        resp = ct.step_response(sys, T=t)
        y = np.asarray(resp.outputs).squeeze()

        t63 = tau * np.log(1 / (1 - 0.632))
        settle = tau * np.log(1 / 0.02)
        print(f"{tau:6.2f}  {t63:10.2f}  {settle:10.2f}  {y[-1]:8.3f}")

        ax.plot(resp.time, y, label=f"tau = {tau} s")

    ax.axhline(K, color="#9aa3b2", ls="--", lw=1)
    ax.set(xlabel="time [s]", ylabel="output", title="First-order step response, K=1")
    ax.legend(loc="lower right")
    ax.grid(alpha=0.3)

    path = OUT / "01_first_order_step.png"
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    print("\nwrote", path)


if __name__ == "__main__":
    main()
