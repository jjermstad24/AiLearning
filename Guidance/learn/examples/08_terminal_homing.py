"""Module 08 - terminal homing with a noisy bearing-only seeker."""

from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guidance_core import los_geometry, wrap_angle

OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)


def fly(noise_std, use_filter, fov=np.deg2rad(60.0), dt=0.01, tmax=40.0, seed=3):
    rng = np.random.default_rng(seed)
    pos = np.zeros(2)
    psi = 0.0
    speed = 220.0
    tpos = np.array([1600.0, 500.0])
    tvel = np.array([-10.0, 25.0])
    N = 3.5
    a = 0.0
    tau = 0.05

    lam_hat = None
    lam_prev = None
    lam_dot_hat = 0.0
    beta = 0.02
    alpha = 0.2

    path_r, path_t, hist_lam, hist_rate, lost = [], [], [], [], False
    min_r = np.inf
    for k in range(int(tmax / dt)):
        r = tpos - pos
        rvel = tvel - speed * np.array([np.cos(psi), np.sin(psi)])
        R, Vc, lam, lam_dot = los_geometry(r, rvel)
        min_r = min(min_r, R)

        meas = lam + rng.normal(0.0, noise_std)
        if use_filter:
            if lam_hat is None:
                lam_hat = meas
            lam_pred = lam_hat + lam_dot_hat * dt
            err = wrap_angle(meas - lam_pred)
            lam_hat = lam_pred + alpha * err
            lam_dot_hat = lam_dot_hat + (beta / dt) * err
            rate = lam_dot_hat
        else:
            rate = wrap_angle(meas - lam_prev) / dt if lam_prev is not None else 0.0
            lam_prev = meas

        if abs(wrap_angle(lam - psi)) > fov:
            lost = True
            break

        a_cmd = N * max(Vc, 0.0) * rate
        a += (a_cmd - a) * dt / tau
        psi += a / speed * dt
        pos = pos + speed * np.array([np.cos(psi), np.sin(psi)]) * dt
        tpos = tpos + tvel * dt

        path_r.append(pos.copy())
        path_t.append(tpos.copy())
        hist_lam.append(lam)
        hist_rate.append(rate)

        if R < 0.25:
            break

    return {
        "miss": min_r,
        "lost": lost,
        "path_r": np.asarray(path_r),
        "path_t": np.asarray(path_t),
        "t": np.arange(len(hist_lam)) * dt,
        "rate": np.asarray(hist_rate),
    }


def main() -> None:
    noise = np.deg2rad(1.5)
    raw = fly(noise, use_filter=False)
    filtered = fly(noise, use_filter=True)
    print(f"raw differentiation: miss = {raw['miss']:7.2f} m, FOV lost = {raw['lost']}")
    print(f"alpha-beta filter:   miss = {filtered['miss']:7.2f} m, FOV lost = {filtered['lost']}")

    fig, (ax_path, ax_rate) = plt.subplots(1, 2, figsize=(9.4, 4.4))
    ax_path.plot(raw["path_r"][:, 0], raw["path_r"][:, 1], color="#4f46e5", label="raw")
    ax_path.plot(filtered["path_r"][:, 0], filtered["path_r"][:, 1], color="#0d9488",
                 label="filtered")
    ax_path.plot(raw["path_t"][:, 0], raw["path_t"][:, 1], "--", color="#9aa3b2", label="target")
    ax_path.set(xlabel="east [m]", ylabel="north [m]", title="Terminal homing with a noisy seeker")
    ax_path.axis("equal")
    ax_path.grid(alpha=0.3)
    ax_path.legend(fontsize=8)

    ax_rate.plot(raw["t"], raw["rate"], color="#4f46e5", alpha=0.5, label="raw")
    ax_rate.plot(filtered["t"], filtered["rate"], color="#0d9488", label="filtered")
    ax_rate.set(xlabel="time [s]", ylabel="LOS rate estimate [rad/s]", title="Noise in the LOS rate")
    ax_rate.grid(alpha=0.3)
    ax_rate.legend(fontsize=8)

    path = OUT / "08_terminal_homing.png"
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    print("wrote", path)


if __name__ == "__main__":
    main()
