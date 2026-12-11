"""Module 00 — verify the Python environment and the control toolbox.

Run from the repository root:
    uv run python learn/examples/00_environment_check.py
"""

import sys

import numpy as np

import control as ct
import matplotlib
import scipy
import sympy


def main() -> None:
    print("Python      :", sys.version.split()[0])
    print("control     :", ct.__version__)
    print("numpy       :", np.__version__)
    print("scipy       :", scipy.__version__)
    print("sympy       :", sympy.__version__)
    print("matplotlib  :", matplotlib.__version__)

    plant = ct.tf([1], [1, 1])          # G(s) = 1 / (s + 1)
    closed = ct.feedback(plant, 1)
    t = np.linspace(0, 8, 801)
    resp = ct.step_response(closed, T=t)

    print()
    print("Closed-loop step response")
    print("  final value :", round(float(np.asarray(resp.outputs).squeeze()[-1]), 6))
    print("  expected    : 0.5  (unity feedback of 1/(s+1) has DC gain 1/2)")
    print()
    print("Environment OK - open learn/index.html to start the course.")


if __name__ == "__main__":
    main()
