"""Module 01 - frames, geodesy and attitude representations."""

from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nav_core import (dcm_body_to_ned, dcm_to_quat, ecef_to_geodetic, ecef_to_ned,
                      geodetic_to_ecef, quat_attitude_error, quat_from_euler, quat_to_dcm)

OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)

LAT, LON, H = 28.5, -80.6, 5.0


def main() -> None:
    ecef = geodetic_to_ecef(LAT, LON, H)
    lat2, lon2, h2 = ecef_to_geodetic(ecef)
    print(f"launch ECEF      = {ecef}")
    print(f"geodetic roundtrip = ({lat2:.8f}, {lon2:.8f}, {h2:.3f})")

    roll, pitch, yaw = np.radians([20.0, -10.0, 35.0])
    C = dcm_body_to_ned(roll, pitch, yaw)
    q = quat_from_euler(roll, pitch, yaw)
    print(f"DCM vs quaternion max diff = {np.max(np.abs(C - quat_to_dcm(q))):.2e}")
    q2 = dcm_to_quat(C)
    print(f"quaternion roundtrip error = {np.degrees(quat_attitude_error(q2, q)):.2e} deg")

    origin = geodetic_to_ecef(LAT, LON, H)
    north_point = geodetic_to_ecef(LAT + 0.01, LON, H)
    print("1 km north in NED =", np.round(ecef_to_ned(north_point, LAT, LON, H), 2))

    fig, ax = plt.subplots(figsize=(6.4, 5.4))
    ax.arrow(0, 0, 1, 0, head_width=0.06, color="#4f46e5", length_includes_head=True)
    ax.text(1.02, 0, "north", color="#4f46e5")
    ax.arrow(0, 0, 0, 1, head_width=0.06, color="#0d9488", length_includes_head=True)
    ax.text(0, 1.04, "east", color="#0d9488")
    body = C.T @ np.array([1.0, 0.0, 0.0])
    ax.arrow(0, 0, body[0], body[1], head_width=0.06, color="#d97706", length_includes_head=True)
    ax.text(body[0] * 1.05, body[1] * 1.05, "body x", color="#d97706")
    ax.set(xlim=(-0.4, 1.4), ylim=(-0.4, 1.4), aspect="equal")
    ax.set(xlabel="north [unit]", ylabel="east [unit]",
           title="NED axes and the body x-axis projected onto the tangent plane")
    ax.grid(alpha=0.3)
    path = OUT / "01_frames.png"
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    print("wrote", path)


if __name__ == "__main__":
    main()
