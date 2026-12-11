"""Module 05 — derive and build a 1-axis satellite attitude model.

Run from the repository root:
    uv run python learn/examples/05_satellite_attitude_model.py

EOM:  J*theta_ddot + c*theta_dot = u + d
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import sympy as sp
import control as ct

OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)


def derive_symbolically():
    """Return the symbolic (A, B) for x = [theta, theta_dot]."""
    t = sp.symbols("t", positive=True)
    J, c = sp.symbols("J c", positive=True)
    uu = sp.Symbol("uu")

    theta = sp.Function("theta")(t)
    theta_d = sp.Derivative(theta, t)
    theta_dd = sp.Derivative(theta, t, 2)
    u = sp.Function("u")(t)

    ode = sp.Eq(J * theta_dd + c * theta_d, u)
    accel = sp.solve(ode, theta_dd)[0].subs(u, uu)

    x1, x2 = sp.symbols("x1 x2")
    f = sp.Matrix([x2, accel.subs({theta: x1, theta_d: x2})])

    A = sp.simplify(f.jacobian([x1, x2]))
    B = sp.simplify(f.jacobian([uu]))
    return A, B


def main() -> None:
    A_sym, B_sym = derive_symbolically()
    print("Symbolic linearization for x = [theta, theta_dot]:")
    print("A =", A_sym)
    print("B =", B_sym)

    J, c = 0.05, 0.01
    A = np.array([[0.0, 1.0], [0.0, -c / J]])
    B = np.array([[0.0], [1.0 / J]])
    C = np.array([[1.0, 0.0], [0.0, 1.0]])
    D = np.array([[0.0], [0.0]])

    axis = ct.ss(
        A, B, C, D,
        states=["theta", "theta_dot"],
        inputs=["torque"],
        outputs=["angle", "rate"],
        name="satellite attitude axis",
    )
    print("\nNumeric model:")
    print(axis)
    print("poles:", np.linalg.eigvals(A))
    print("controllable:", np.linalg.matrix_rank(ct.ctrb(A, B)) == A.shape[0])
    print("observable  :", np.linalg.matrix_rank(ct.obsv(A, C)) == A.shape[0])

    t = np.linspace(0, 6, 601)
    resp = ct.step_response(axis, T=t)
    outputs = np.squeeze(np.asarray(resp.outputs))

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7.4, 5.6), sharex=True)
    ax1.plot(resp.time, outputs[0], color="#4f46e5")
    ax1.set_ylabel("angle [rad]")
    ax1.set_title("Open-loop unit-torque response of a free satellite axis")
    ax1.grid(alpha=0.3)
    ax2.plot(resp.time, outputs[1], color="#0d9488")
    ax2.set_ylabel("rate [rad/s]")
    ax2.set_xlabel("time [s]")
    ax2.grid(alpha=0.3)

    path = OUT / "05_satellite_open_loop.png"
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    print("\nwrote", path)
    print("\nNote: a constant torque produces a ramp in angle - there is no natural damping.")


if __name__ == "__main__":
    main()
