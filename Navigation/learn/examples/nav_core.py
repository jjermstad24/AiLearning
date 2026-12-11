"""Shared frame, quaternion and geodesy helpers for the Navigation Lab."""

from __future__ import annotations

import numpy as np

G0 = 9.80665
WGS84_A = 6378137.0
WGS84_E2 = 6.69437999014e-3


def wrap_angle(a):
    return (a + np.pi) % (2.0 * np.pi) - np.pi


def skew(v):
    x, y, z = v
    return np.array([[0.0, -z, y], [z, 0.0, -x], [-y, x, 0.0]])


def rot_x(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[1.0, 0.0, 0.0], [0.0, c, -s], [0.0, s, c]])


def rot_y(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, 0.0, s], [0.0, 1.0, 0.0], [-s, 0.0, c]])


def rot_z(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])


def dcm_body_to_ned(roll, pitch, yaw):
    """3-2-1 Euler sequence: yaw, then pitch, then roll."""
    return rot_z(yaw) @ rot_y(pitch) @ rot_x(roll)


def quat_multiply(a, b):
    a0, a1, a2, a3 = a
    b0, b1, b2, b3 = b
    return np.array([
        a0 * b0 - a1 * b1 - a2 * b2 - a3 * b3,
        a0 * b1 + a1 * b0 + a2 * b3 - a3 * b2,
        a0 * b2 - a1 * b3 + a2 * b0 + a3 * b1,
        a0 * b3 + a1 * b2 - a2 * b1 + a3 * b0,
    ])


def quat_from_euler(roll, pitch, yaw):
    qx = np.array([np.cos(roll / 2), np.sin(roll / 2), 0.0, 0.0])
    qy = np.array([np.cos(pitch / 2), 0.0, np.sin(pitch / 2), 0.0])
    qz = np.array([np.cos(yaw / 2), 0.0, 0.0, np.sin(yaw / 2)])
    return quat_multiply(qz, quat_multiply(qy, qx))


def quat_from_rotvec(phi):
    angle = float(np.linalg.norm(phi))
    if angle < 1e-12:
        return np.array([1.0, 0.0, 0.0, 0.0])
    axis = np.asarray(phi, dtype=float) / angle
    return np.concatenate(([np.cos(angle / 2)], axis * np.sin(angle / 2)))


def quat_to_dcm(q):
    q = np.asarray(q, dtype=float)
    q = q / np.linalg.norm(q)
    q0, q1, q2, q3 = q
    return np.array([
        [1 - 2 * (q2**2 + q3**2), 2 * (q1 * q2 - q0 * q3), 2 * (q1 * q3 + q0 * q2)],
        [2 * (q1 * q2 + q0 * q3), 1 - 2 * (q1**2 + q3**2), 2 * (q2 * q3 - q0 * q1)],
        [2 * (q1 * q3 - q0 * q2), 2 * (q2 * q3 + q0 * q1), 1 - 2 * (q1**2 + q2**2)],
    ])


def dcm_to_quat(C):
    C = np.asarray(C, dtype=float)
    tr = np.trace(C)
    if tr > 0.0:
        s = np.sqrt(tr + 1.0) * 2.0
        q = np.array([0.25 * s, (C[2, 1] - C[1, 2]) / s,
                      (C[0, 2] - C[2, 0]) / s, (C[1, 0] - C[0, 1]) / s])
    elif C[0, 0] > C[1, 1] and C[0, 0] > C[2, 2]:
        s = np.sqrt(1.0 + C[0, 0] - C[1, 1] - C[2, 2]) * 2.0
        q = np.array([(C[2, 1] - C[1, 2]) / s, 0.25 * s,
                      (C[0, 1] + C[1, 0]) / s, (C[0, 2] + C[2, 0]) / s])
    elif C[1, 1] > C[2, 2]:
        s = np.sqrt(1.0 + C[1, 1] - C[0, 0] - C[2, 2]) * 2.0
        q = np.array([(C[0, 2] - C[2, 0]) / s, (C[0, 1] + C[1, 0]) / s,
                      0.25 * s, (C[1, 2] + C[2, 1]) / s])
    else:
        s = np.sqrt(1.0 + C[2, 2] - C[0, 0] - C[1, 1]) * 2.0
        q = np.array([(C[1, 0] - C[0, 1]) / s, (C[0, 2] + C[2, 0]) / s,
                      (C[1, 2] + C[2, 1]) / s, 0.25 * s])
    return q / np.linalg.norm(q)


def quat_attitude_error(q_est, q_true):
    """Angle of the small rotation that takes q_est to q_true."""
    q_err = quat_multiply(q_true, np.array([q_est[0], -q_est[1], -q_est[2], -q_est[3]]))
    if q_err[0] < 0.0:
        q_err = -q_err
    return float(2.0 * np.arccos(np.clip(q_err[0], -1.0, 1.0)))


def geodetic_to_ecef(lat, lon, h):
    lat, lon = np.radians(lat), np.radians(lon)
    n = WGS84_A / np.sqrt(1.0 - WGS84_E2 * np.sin(lat) ** 2)
    x = (n + h) * np.cos(lat) * np.cos(lon)
    y = (n + h) * np.cos(lat) * np.sin(lon)
    z = (n * (1.0 - WGS84_E2) + h) * np.sin(lat)
    return np.array([x, y, z])


def ecef_to_geodetic(xyz):
    x, y, z = xyz
    lon = np.arctan2(y, x)
    p = np.hypot(x, y)
    lat = np.arctan2(z, p * (1.0 - WGS84_E2))
    h = 0.0
    for _ in range(10):
        n = WGS84_A / np.sqrt(1.0 - WGS84_E2 * np.sin(lat) ** 2)
        h = p / max(np.cos(lat), 1e-12) - n
        lat = np.arctan2(z, p * (1.0 - WGS84_E2 * n / (n + h)))
    return np.degrees(lat), np.degrees(lon), h


def ecef_to_ned(xyz, lat, lon, h):
    origin = geodetic_to_ecef(lat, lon, h)
    lat, lon = np.radians(lat), np.radians(lon)
    r = np.array([
        [-np.sin(lat) * np.cos(lon), -np.sin(lat) * np.sin(lon), np.cos(lat)],
        [-np.sin(lon), np.cos(lon), 0.0],
        [-np.cos(lat) * np.cos(lon), -np.cos(lat) * np.sin(lon), -np.sin(lat)],
    ])
    return r @ (np.asarray(xyz) - origin)


def triad(v1_body, v2_body, v1_nav, v2_nav):
    def basis(v1, v2):
        t1 = v1 / np.linalg.norm(v1)
        t2 = np.cross(v1, v2)
        t2 = t2 / np.linalg.norm(t2)
        t3 = np.cross(t1, t2)
        return np.column_stack([t1, t2, t3])

    tb = basis(np.asarray(v1_body, float), np.asarray(v2_body, float))
    tn = basis(np.asarray(v1_nav, float), np.asarray(v2_nav, float))
    return tn @ tb.T
