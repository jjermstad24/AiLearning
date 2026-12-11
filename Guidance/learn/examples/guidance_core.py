"""Small 2D guidance simulation core shared by the Guidance Lab examples.

The rocket flies at constant speed and steers with lateral acceleration. The target
can accelerate. All angles are radians in a single inertial frame (+x east, +y north).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


def wrap_angle(a):
    return (a + np.pi) % (2.0 * np.pi) - np.pi


def los_geometry(r, v):
    """Return range, closing velocity, LOS angle and LOS rate."""
    R = float(np.linalg.norm(r))
    if R < 1e-9:
        return 0.0, 0.0, 0.0, 0.0
    Vc = float(-np.dot(r, v) / R)
    lam = float(np.arctan2(r[1], r[0]))
    lam_dot = float((r[0] * v[1] - r[1] * v[0]) / (R * R))
    return R, Vc, lam, lam_dot


@dataclass
class Intercept:
    t: np.ndarray
    pos: np.ndarray
    heading: np.ndarray
    target_pos: np.ndarray
    target_vel: np.ndarray
    accel_cmd: np.ndarray
    accel_actual: np.ndarray
    los: np.ndarray
    los_rate: np.ndarray
    rng: np.ndarray
    miss: float
    closest_time: float


def simulate(
    rocket_pos=(0.0, 0.0),
    rocket_speed=200.0,
    rocket_heading=0.0,
    target_pos=(1000.0, 500.0),
    target_vel=(0.0, 40.0),
    target_acc=(0.0, 0.0),
    target_acc_est=None,
    accel_start=0.0,
    accel_stop=1e9,
    law="pn",
    N=3.0,
    dt=0.01,
    tmax=60.0,
    a_max=150.0,
    tau=0.05,
    k_pursuit=3.0,
    lead=0.0,
    noise_std=0.0,
    seed=0,
):
    """Fly one engagement and return the trajectory and miss distance.

    law is one of: "pursuit", "pn", "apn", "zem".
    noise_std adds Gaussian noise to the measured LOS angle before guidance.
    """
    rng = np.random.default_rng(seed)
    pos = np.asarray(rocket_pos, dtype=float).copy()
    tpos = np.asarray(target_pos, dtype=float).copy()
    tvel = np.asarray(target_vel, dtype=float).copy()
    tacc = np.asarray(target_acc, dtype=float).copy()
    tacc_est = tacc if target_acc_est is None else np.asarray(target_acc_est, dtype=float)
    psi = float(rocket_heading)
    a_actual = 0.0

    hist = {k: [] for k in ("t", "pos", "psi", "tpos", "tvel", "acmd", "aact", "los", "losdot", "rng")}
    min_R = np.inf
    min_t = 0.0
    min_idx = 0
    total = int(tmax / dt)

    for k in range(total):
        t = k * dt
        active = accel_start <= t < accel_stop
        tacc_now = tacc if active else np.zeros(2)
        tacc_est_now = tacc_est if active else np.zeros(2)
        r = tpos - pos
        rvel = tvel - rocket_speed * np.array([np.cos(psi), np.sin(psi)])
        R, Vc, lam, lam_dot = los_geometry(r, rvel)
        if R < min_R:
            min_R, min_t, min_idx = R, t, k

        lam_meas = lam
        if noise_std > 0.0:
            lam_meas += rng.normal(0.0, noise_std)

        if law == "pursuit":
            a_cmd = k_pursuit * rocket_speed * wrap_angle(lam_meas - psi)
        elif law == "none":
            a_cmd = 0.0
        elif law == "deviated":
            a_cmd = k_pursuit * rocket_speed * wrap_angle(lam_meas + lead - psi)
        elif law == "pn":
            a_cmd = N * max(Vc, 0.0) * lam_dot
        elif law == "apn":
            u = r / max(R, 1e-9)
            a_t_perp = u[0] * tacc_est_now[1] - u[1] * tacc_est_now[0]
            a_cmd = N * max(Vc, 0.0) * lam_dot + 0.5 * N * a_t_perp
        elif law == "zem":
            tgo = R / max(Vc, 1e-6)
            zem = r + rvel * tgo + 0.5 * tacc_est_now * tgo * tgo
            a_vec = 3.0 * zem / (tgo * tgo)
            vhat = np.array([np.cos(psi), np.sin(psi)])
            a_cmd = vhat[0] * a_vec[1] - vhat[1] * a_vec[0]
        else:
            raise ValueError(f"unknown law: {law}")

        a_cmd = float(np.clip(a_cmd, -a_max, a_max))
        a_actual += (a_cmd - a_actual) * dt / max(tau, 1e-6)
        psi += a_actual / rocket_speed * dt
        pos = pos + rocket_speed * np.array([np.cos(psi), np.sin(psi)]) * dt
        tpos = tpos + tvel * dt
        tvel = tvel + tacc_now * dt

        hist["t"].append(t)
        hist["pos"].append(pos.copy())
        hist["psi"].append(psi)
        hist["tpos"].append(tpos.copy())
        hist["tvel"].append(tvel.copy())
        hist["acmd"].append(a_cmd)
        hist["aact"].append(a_actual)
        hist["los"].append(lam)
        hist["losdot"].append(lam_dot)
        hist["rng"].append(R)

        if k > 20 and R > min_R + 1.0 and Vc < 0.0:
            break
        if R < 0.25:
            break

    out = {k: np.asarray(v) for k, v in hist.items()}
    return Intercept(
        t=out["t"],
        pos=out["pos"],
        heading=out["psi"],
        target_pos=out["tpos"],
        target_vel=out["tvel"],
        accel_cmd=out["acmd"],
        accel_actual=out["aact"],
        los=out["los"],
        los_rate=out["losdot"],
        rng=out["rng"],
        miss=float(min_R),
        closest_time=float(min_t),
    )


def predicted_intercept(rocket_pos, rocket_speed, target_pos, target_vel, iterations=20):
    """Fixed-point predicted intercept point for a constant-speed rocket."""
    rp = np.asarray(rocket_pos, dtype=float)
    tp = np.asarray(target_pos, dtype=float)
    tv = np.asarray(target_vel, dtype=float)
    tgo = float(np.linalg.norm(tp - rp) / rocket_speed)
    for _ in range(iterations):
        pip = tp + tv * tgo
        tgo = float(np.linalg.norm(pip - rp) / rocket_speed)
    return tp + tv * tgo, tgo
