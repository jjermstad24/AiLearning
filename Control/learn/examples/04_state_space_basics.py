"""Module 06 — state space: poles, controllability, observability, discretization.

Run from the repository root:
    uv run python learn/examples/04_state_space_basics.py

Example plant: mass-spring-damper  m*x_ddot + c*x_dot + k*x = F
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import control as ct

OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)

M, C_DAMP, K = 1.0, 0.5, 4.0


def main() -> None:
    A = np.array([[0.0, 1.0], [-K / M, -C_DAMP / M]])
    B = np.array([[0.0], [1.0 / M]])
    C = np.array([[1.0, 0.0]])
    D = np.array([[0.0]])

    sys = ct.ss(
        A, B, C, D,
        states=["x", "x_dot"],
        inputs=["force"],
        outputs=["position"],
        name="mass-spring-damper",
    )
    print(sys)
    print("poles (eig(A)):", np.linalg.eigvals(A))

    ctrb_rank = np.linalg.matrix_rank(ct.ctrb(A, B))
    obsv_rank = np.linalg.matrix_rank(ct.obsv(A, C))
    print(f"controllability rank: {ctrb_rank} of {A.shape[0]}")
    print(f"observability  rank: {obsv_rank} of {A.shape[0]}")

    Ts = 0.02
    sys_d = ct.c2d(sys, Ts, method="zoh")
    print("\nDiscrete-time model (ZOH, Ts = 0.02 s):")
    print("Ad =", np.round(sys_d.A, 4))
    print("Bd =", np.round(sys_d.B, 4))

    t = np.linspace(0, 8, 801)
    r_c = ct.step_response(sys, T=t)
    t_d = np.arange(0, 8, Ts)
    r_d = ct.step_response(sys_d, T=t_d)

    fig, ax = plt.subplots(figsize=(7.2, 4))
    ax.plot(r_c.time, np.asarray(r_c.outputs).squeeze(), label="continuous")
    ax.plot(
        r_d.time,
        np.asarray(r_d.outputs).squeeze(),
        "o",
        ms=3,
        label=f"discrete, Ts={Ts} s",
    )
    ax.set(xlabel="time [s]", ylabel="position", title="Continuous vs zero-order-hold step response")
    ax.legend()
    ax.grid(alpha=0.3)

    path = OUT / "04_state_space.png"
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    print("wrote", path)


if __name__ == "__main__":
    main()
