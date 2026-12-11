"""Module 07 - predicted intercept point and Lambert's problem."""

from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guidance_core import predicted_intercept

OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)


def quadratic_intercept(rocket_pos, rocket_speed, target_pos, target_vel):
    d = np.asarray(target_pos, dtype=float) - np.asarray(rocket_pos, dtype=float)
    tv = np.asarray(target_vel, dtype=float)
    a = float(np.dot(tv, tv) - rocket_speed**2)
    b = float(2.0 * np.dot(d, tv))
    c = float(np.dot(d, d))
    roots = np.roots([a, b, c])
    positive = [r.real for r in roots if abs(r.imag) < 1e-9 and r.real > 0.0]
    if not positive:
        return None, None
    tgo = min(positive)
    return np.asarray(target_pos, dtype=float) + tv * tgo, tgo


def stumpff_c(z):
    if z > 1e-8:
        return (1.0 - np.cos(np.sqrt(z))) / z
    if z < -1e-8:
        return (np.cosh(np.sqrt(-z)) - 1.0) / (-z)
    return 0.5


def stumpff_s(z):
    if z > 1e-8:
        sz = np.sqrt(z)
        return (sz - np.sin(sz)) / sz**3
    if z < -1e-8:
        sz = np.sqrt(-z)
        return (np.sinh(sz) - sz) / sz**3
    return 1.0 / 6.0


def lambert(r1, r2, dt, mu=3.986004418e14):
    r1 = np.asarray(r1, dtype=float)
    r2 = np.asarray(r2, dtype=float)
    r1n = float(np.linalg.norm(r1))
    r2n = float(np.linalg.norm(r2))
    cos_dnu = float(np.clip(np.dot(r1, r2) / (r1n * r2n), -1.0, 1.0))
    cross_z = float(r1[0] * r2[1] - r1[1] * r2[0]) if r1.size >= 2 else 0.0
    dnu = np.arccos(cos_dnu)
    if cross_z < 0.0:
        dnu = 2.0 * np.pi - dnu
    A = np.sin(dnu) * np.sqrt(r1n * r2n / max(1.0 - cos_dnu, 1e-12))

    def y_of(z):
        C = stumpff_c(z)
        S = stumpff_s(z)
        return r1n + r2n + A * (z * S - 1.0) / np.sqrt(C)

    def f(z):
        y = y_of(z)
        if y < 0.0:
            return np.nan
        C = stumpff_c(z)
        S = stumpff_s(z)
        x = np.sqrt(y / C)
        return x**3 * S + A * np.sqrt(y) - np.sqrt(mu) * dt

    zs = np.linspace(-4 * np.pi**2 + 1e-4, 4 * np.pi**2 - 1e-4, 2000)
    root = None
    for z0, z1 in zip(zs[:-1], zs[1:]):
        f0, f1 = f(z0), f(z1)
        if np.isfinite(f0) and np.isfinite(f1) and f0 * f1 < 0.0:
            root = brentq(f, z0, z1)
            break
    if root is None:
        raise RuntimeError("Lambert root not found")

    y = y_of(root)
    fcoef = 1.0 - y / r1n
    g = A * np.sqrt(y / mu)
    gdot = 1.0 - y / r2n
    v1 = (r2 - fcoef * r1) / g
    v2 = (gdot * r2 - r1) / g
    return v1, v2


def propagate_two_body(r0, v0, dt, mu=3.986004418e14):
    def rhs(_t, y):
        r = y[:3]
        v = y[3:]
        rn = np.linalg.norm(r)
        return np.concatenate([v, -mu * r / rn**3])

    sol = solve_ivp(rhs, (0.0, dt), np.concatenate([r0, v0]),
                    rtol=1e-10, atol=1e-6, dense_output=True)
    return sol.y[:3, -1], sol.y[3:, -1]


def main() -> None:
    rocket = np.array([0.0, 0.0])
    target = np.array([1500.0, 700.0])
    tvel = np.array([-20.0, 25.0])
    speed = 220.0

    pip_iter, tgo_iter = predicted_intercept(rocket, speed, target, tvel)
    pip_quad, tgo_quad = quadratic_intercept(rocket, speed, target, tvel)
    print(f"iterative PIP: tgo = {tgo_iter:6.2f} s at {pip_iter}")
    print(f"quadratic PIP: tgo = {tgo_quad:6.2f} s at {pip_quad}")

    mu = 3.986004418e14
    r1 = np.array([7000e3, 0.0, 0.0])
    r2 = np.array([0.0, 7000e3, 0.0])
    dt = 1500.0
    v1, v2 = lambert(r1, r2, dt, mu)
    r_end, _ = propagate_two_body(r1, v1, dt, mu)
    print(f"\nLambert v1 = {v1} m/s")
    print(f"Lambert propagation error = {np.linalg.norm(r_end - r2):.1f} m")

    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    ax.plot([rocket[0], pip_iter[0]], [rocket[1], pip_iter[1]],
            "--", color="#4f46e5", label="iterative PIP")
    ax.plot([target[0], pip_iter[0]], [target[1], pip_iter[1]],
            ":", color="#d97706", label="target path")
    ax.plot(target[0], target[1], "s", color="#d97706")
    ax.plot(pip_iter[0], pip_iter[1], "*", ms=14, color="#0d9488", label="predicted intercept")
    ax.set(xlabel="east [m]", ylabel="north [m]", title="Aim where the target will be")
    ax.axis("equal")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    path = OUT / "07_intercept_lambert.png"
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    print("wrote", path)


if __name__ == "__main__":
    main()
