"""Module 04 — PID lab starter: 1-axis satellite attitude loop.

Run from the repository root:
    uv run python learn/examples/03_pid_tuning.py

This file is a STARTING POINT. The baseline gains below do not meet every spec.
Your job is to fill in the TODOs and defend the final numbers.

Plant:  J*theta_ddot + c*theta_dot = u + d
        J = 0.05 kg m^2, c = 0.01 N m s, |u| <= 0.2 N m
Output: theta [rad]
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)

J = 0.05
C_DAMP = 0.01
U_MAX = 0.2
DT = 0.01
T_END = 20.0
NOISE_STD = 0.002


def simulate(kp, ki, kd, *, reference=1.0, disturbance=0.0, seed=1):
    """Closed-loop simulation with saturation, measurement noise and anti-windup.

    Returns a dict of arrays: t, y, u, r.
    """
    rng = np.random.default_rng(seed)
    n = int(T_END / DT)
    A = np.array([[0.0, 1.0], [0.0, -C_DAMP / J]])
    B = np.array([0.0, 1.0 / J])

    x = np.zeros(2)
    integral = 0.0
    y_prev = 0.0

    t = np.arange(n) * DT
    y_hist = np.zeros(n)
    u_hist = np.zeros(n)

    for k in range(n):
        y_meas = x[0] + rng.normal(0.0, NOISE_STD)
        e = reference - y_meas

        # TODO: replace this raw derivative with a filtered derivative.
        d = 0.0 if k == 0 else (y_meas - y_prev) / DT
        y_prev = y_meas

        integral += e * DT
        u_unsat = kp * e + ki * integral - kd * d
        u = float(np.clip(u_unsat, -U_MAX, U_MAX))

        # TODO: replace this simple conditional integration with back-calculation
        # or a proper clamping scheme, then compare the response.
        if u != u_unsat and e * u_unsat > 0.0:
            integral -= e * DT

        y_hist[k] = x[0]
        u_hist[k] = u

        dx = A @ x + B * (u + disturbance)
        x = x + DT * dx

    return {"t": t, "y": y_hist, "u": u_hist, "r": np.full(n, reference)}


def step_metrics(t, y, r):
    final = float(np.mean(y[-int(0.1 * len(y)):]))
    overshoot = max(0.0, (float(np.max(y)) - r) / r * 100.0) if r > 0 else 0.0
    band = 0.02 * abs(r)
    outside = np.where(np.abs(y - r) > band)[0]
    settle = float(t[outside[-1]]) if len(outside) else 0.0
    return {
        "final": final,
        "overshoot_pct": overshoot,
        "settle_2pct_s": settle,
    }


def report(name, result):
    m = step_metrics(result["t"], result["y"], result["r"][0])
    peak_u = float(np.max(np.abs(result["u"])))
    print(
        f"{name:12s} final={m['final']:.3f} rad  "
        f"overshoot={m['overshoot_pct']:5.1f}%  "
        f"settle={m['settle_2pct_s']:5.2f} s  peak|u|={peak_u:.3f} N m"
    )


def main() -> None:
    # TODO: tune these. Baseline is intentionally conservative / imperfect.
    p_gains = dict(kp=0.05, ki=0.0, kd=0.0)
    pd_gains = dict(kp=0.072, ki=0.0, kd=0.086)
    pid_gains = dict(kp=0.072, ki=0.03, kd=0.086)

    p = simulate(**p_gains)
    pd = simulate(**pd_gains)
    pid = simulate(**pid_gains, disturbance=0.01)

    print("PID lab baseline (spec: settle <= 4 s, overshoot <= 10%, zero disturbance error)")
    report("P only", p)
    report("PD", pd)
    report("PID + dist", pid)
    print()
    print("TODO checklist")
    print("  [ ] tune kp/ki/kd to meet the spec")
    print("  [ ] filter the derivative")
    print("  [ ] improve anti-windup")
    print("  [ ] run a 30 deg slew (0.524 rad) to exercise saturation")
    print("  [ ] plot torque and angle for P, PD and PID")

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 6), sharex=True)
    for name, res in [("P only", p), ("PD", pd), ("PID + dist", pid)]:
        ax1.plot(res["t"], res["y"], label=name)
        ax2.plot(res["t"], res["u"], label=name)
    ax1.axhline(1.0, color="#9aa3b2", ls="--", lw=1)
    ax1.set_ylabel("angle [rad]")
    ax1.set_title("PID lab — closed-loop angle and torque")
    ax1.legend(loc="lower right")
    ax1.grid(alpha=0.3)
    ax2.set_ylabel("torque [N m]")
    ax2.set_xlabel("time [s]")
    ax2.legend(loc="lower right")
    ax2.grid(alpha=0.3)

    path = OUT / "03_pid_lab.png"
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    print("\nwrote", path)


if __name__ == "__main__":
    main()
