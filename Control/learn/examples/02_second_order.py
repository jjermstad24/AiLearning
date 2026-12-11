"""Module 02 — second-order step response: damping, overshoot and settling.

Run from the repository root:
    uv run python learn/examples/02_second_order.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import control as ct

OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)

WN = 1.0
ZETAS = [0.1, 0.3, 0.7, 1.0]


def metrics(sys, t):
    """Return (overshoot %, settling time s, final value)."""
    resp = ct.step_response(sys, T=t)
    y = np.asarray(resp.outputs).squeeze()
    final = float(y[-1])
    peak = float(np.max(y))
    overshoot = max(0.0, (peak - final) / final * 100.0)

    band = 0.02 * abs(final)
    outside = np.where(np.abs(y - final) > band)[0]
    settle = float(t[outside[-1]]) if len(outside) else 0.0
    return overshoot, settle, final


def main() -> None:
    t = np.linspace(0, 14, 1401)
    fig, ax = plt.subplots(figsize=(7.2, 4))

    print(f"{'zeta':>6}  {'overshoot %':>12}  {'settle 2%':>10}  {'final':>8}")
    for zeta in ZETAS:
        sys = ct.tf([WN**2], [1, 2 * zeta * WN, WN**2])
        resp = ct.step_response(sys, T=t)
        y = np.asarray(resp.outputs).squeeze()
        overshoot, settle, final = metrics(sys, t)
        print(f"{zeta:6.2f}  {overshoot:12.2f}  {settle:10.2f}  {final:8.3f}")
        ax.plot(resp.time, y, label=f"zeta = {zeta}")

    ax.axhline(1.0, color="#9aa3b2", ls="--", lw=1)
    ax.set(
        xlabel="time [s]",
        ylabel="output",
        title=f"Second-order step response (wn = {WN} rad/s)",
    )
    ax.set_ylim(-0.2, 2.0)
    ax.legend(loc="upper right", ncol=2)
    ax.grid(alpha=0.3)

    path = OUT / "02_second_order.png"
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    print("\nwrote", path)


if __name__ == "__main__":
    main()
