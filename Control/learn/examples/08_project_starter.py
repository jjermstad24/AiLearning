"""Module 10 — Satellite ADCS capstone starter (multi-stage mission).

Run from the repository root:
    uv run python learn/examples/08_project_starter.py

Mission: separate from a host, detumble, acquire attitude, then point a payload
boresight at a non-cooperative object and track it.

This scaffold is intentionally incomplete. The TODOs follow the milestones on
the capstone page. Fill them in, add tests, and keep the simulation honest.

Milestones
----------
M1  one-axis model + mode skeleton
M2  nonlinear 3-axis plant with quaternion, wheels and disturbances
M3  detumble from a realistic deployment rate
M4  EKF estimates attitude and gyro bias
M5  acquisition + LOS tracking of a non-cooperative target
M6  Monte Carlo + perturbations + report
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, auto

import numpy as np


class Mode(Enum):
    DEPLOY = auto()
    DETUMBLE = auto()
    ACQUIRE = auto()
    TRACK = auto()
    SEARCH = auto()
    SAFE = auto()


# ---------------------------------------------------------------------------
# Configuration — locked mission decisions live here.
# ---------------------------------------------------------------------------

@dataclass
class Config:
    inertia: np.ndarray = field(default_factory=lambda: np.diag([0.05, 0.06, 0.04]))
    wheel_axes: np.ndarray = field(default_factory=lambda: np.eye(3))
    wheel_inertia: float = 1e-4
    torque_max: float = 0.02
    momentum_max: float = 0.05
    orbit_altitude_m: float = 500e3
    boresight_axis: np.ndarray = field(default_factory=lambda: np.array([0.0, 0.0, 1.0]))

    # Mission timing (seconds from separation).
    t_deploy_end: float = 60.0
    t_detumble_end: float = 180.0
    t_acquire_end: float = 240.0

    # Deployment and detumble.
    initial_rate_max: float = np.deg2rad(5.0)
    detumble_rate_threshold: float = np.deg2rad(0.1)
    detumble_hold_time: float = 5.0
    detumble_gain: float = 0.2

    # Acquisition and tracking.
    acquire_los_threshold: float = np.deg2rad(2.0)
    track_lost_reacquire_s: float = 2.0
    track_lost_search_s: float = 10.0

    # Sensors.
    gyro_rate_hz: float = 100.0
    star_tracker_rate_hz: float = 2.0
    sun_sensor_rate_hz: float = 10.0
    camera_rate_hz: float = 5.0
    camera_fov: float = np.deg2rad(10.0)
    gyro_bias: np.ndarray = field(default_factory=lambda: np.deg2rad([0.01, 0.01, 0.01]))
    gyro_noise: np.ndarray = field(default_factory=lambda: np.deg2rad([0.02, 0.02, 0.02]))
    star_noise: float = np.deg2rad(0.02)
    sun_noise: float = np.deg2rad(1.0)
    camera_noise: float = np.deg2rad(0.05)
    camera_false_detect_rate: float = 0.01

    # Non-cooperative target geometry (replace with a trajectory if you want).
    target_range_m: float = 1000.0

    # Controller (start per-axis, then move to LQR).
    wn: float = 0.08
    zeta: float = 0.9
    K: np.ndarray | None = None
    Ki: np.ndarray | None = None

    # Estimator noise covariances (tune with the consistency checks).
    Q: np.ndarray = field(default_factory=lambda: np.diag([1e-8] * 6))
    R_star: float = np.deg2rad(0.05) ** 2
    R_sun: float = np.deg2rad(1.0) ** 2

    t_end: float = 360.0
    dt: float = 0.01


# ---------------------------------------------------------------------------
# Plant
# ---------------------------------------------------------------------------

def quaternion_kinematics(q: np.ndarray, omega: np.ndarray) -> np.ndarray:
    """q_dot = 0.5 * q (x) [0, omega]."""
    # TODO: implement quaternion product and kinematics.
    raise NotImplementedError("M2: quaternion kinematics")


def plant_derivative(
    q: np.ndarray,
    omega: np.ndarray,
    wheel_rates: np.ndarray,
    tau_body: np.ndarray,
    tau_dist: np.ndarray,
    cfg: Config,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return (q_dot, omega_dot, wheel_rate_dot) for the nonlinear plant."""
    # TODO: Euler's equation with wheel momentum, and wheel spin dynamics.
    #   J w_dot + w x (J w + h_w) = tau_body + tau_dist
    #   Jw_i * Omega_dot_i = tau_wheel_i
    raise NotImplementedError("M2: nonlinear plant derivative")


def disturbances(t: float, q: np.ndarray, cfg: Config) -> np.ndarray:
    """Gravity gradient + SRP + residual magnetic dipole (start with one)."""
    # TODO: start with gravity gradient, then add the others one at a time.
    return np.zeros(3)


def initial_state(cfg: Config, rng):
    """Deployment state: random tumble up to initial_rate_max per axis."""
    # TODO: random quaternion, random body rate within the deployment limit.
    raise NotImplementedError("M2: deployment initial state")


# ---------------------------------------------------------------------------
# Sensors
# ---------------------------------------------------------------------------

def gyro(omega: np.ndarray, bias: np.ndarray, cfg: Config, rng) -> np.ndarray:
    # TODO: true rate + bias + white noise.
    return omega + bias


def star_tracker(q: np.ndarray, cfg: Config, rng) -> np.ndarray:
    # TODO: noisy absolute attitude (quaternion).
    return q


def sun_sensor(q: np.ndarray, cfg: Config, rng) -> np.ndarray:
    # TODO: sun vector in body frame with noise.
    return np.array([1.0, 0.0, 0.0])


def camera(
    q: np.ndarray,
    target_dir_body: np.ndarray,
    cfg: Config,
    rng,
):
    """Return (bearing_in_body, confidence, valid) for a non-cooperative target.

    The camera gives a bearing only: no range and no target attitude.
    """
    # TODO: project the true target direction, add noise, apply FOV and
    # false-detection/dropout logic. The bearing is used directly by the
    # TRACK controller to compute the line-of-sight error.
    return cfg.boresight_axis.copy(), 1.0, True


# ---------------------------------------------------------------------------
# Estimator (error-state EKF)
# ---------------------------------------------------------------------------

def estimator_predict(q_hat, b_hat, P, gyro_meas, dt, cfg: Config):
    # TODO: propagate quaternion with (gyro_meas - b_hat) and inflate covariance.
    raise NotImplementedError("M4: EKF predict")


def estimator_update(q_hat, b_hat, P, measurement, kind, cfg: Config):
    # TODO: innovation, covariance update, error-state injection.
    raise NotImplementedError("M4: EKF update")


# ---------------------------------------------------------------------------
# Mode manager
# ---------------------------------------------------------------------------

def mode_manager(t, mode, omega_hat, cam, attitude_valid, timers, cfg: Config):
    """Finite-state machine with timers and hysteresis.

    Returns (new_mode, updated_timers).
    """
    # TODO: implement all transitions from the capstone table. Hints:
    #   DEPLOY  -> DETUMBLE when t >= t_deploy_end
    #   DETUMBLE-> ACQUIRE when rate < threshold for hold_time and attitude valid
    #   ACQUIRE -> TRACK when camera valid and LOS error < acquire threshold
    #   TRACK   -> ACQUIRE / SEARCH on target loss timers
    #   any     -> SAFE on loss of attitude knowledge
    if mode is Mode.DEPLOY and t >= cfg.t_deploy_end:
        return Mode.DETUMBLE, timers
    return mode, timers


# ---------------------------------------------------------------------------
# Controllers
# ---------------------------------------------------------------------------

def detumble_control(omega_hat: np.ndarray, cfg: Config) -> np.ndarray:
    # TODO: tune. Rate feedback drains energy; wheels saturate downstream.
    return -cfg.detumble_gain * omega_hat


def acquire_control(q_hat, omega_hat, q_cmd, cfg: Config) -> np.ndarray:
    # TODO: quaternion error, PD / LQR, slew-rate limit.
    raise NotImplementedError("M5: acquire controller")


def track_control(bearing_body, omega_hat, q_hat, cfg: Config) -> np.ndarray:
    """Drive the boresight toward the measured target bearing.

    LOS error: e_los = bearing_body x boresight_axis.
    """
    # TODO: map the LOS error to torque, add rate damping and optional
    # feedforward, then let the allocator saturate.
    raise NotImplementedError("M5: LOS tracking controller")


def safe_control(q_hat, omega_hat, cfg: Config) -> np.ndarray:
    # TODO: sun-safe attitude (or hold) and rate damping.
    return -cfg.detumble_gain * omega_hat


# ---------------------------------------------------------------------------
# Allocation
# ---------------------------------------------------------------------------

def allocate(tau_desired: np.ndarray, cfg: Config) -> np.ndarray:
    # TODO: solve W @ tau_wheel = -tau_desired, then saturate.
    return np.zeros(cfg.wheel_axes.shape[1])


# ---------------------------------------------------------------------------
# Simulation and validation
# ---------------------------------------------------------------------------

def simulate(cfg: Config, seed: int = 0):
    """Run one closed-loop simulation and return logged arrays."""
    # TODO: sensor scheduling, estimator, mode manager, controllers, RK4 plant.
    # Log at minimum: time, mode, true and estimated attitude/rate, target
    # bearing, LOS error, wheel torques, wheel momentum, covariance.
    raise NotImplementedError("M5: closed-loop simulation")


def validate(log) -> dict:
    """Compute the mission metrics from a simulation log."""
    # TODO: detumble time, acquire time, LOS 3-sigma, LOS rate, mode
    # transitions, actuator limits, estimator consistency (NIS).
    raise NotImplementedError("M6: validation metrics")


def main() -> None:
    cfg = Config()
    print("Satellite ADCS capstone starter - multi-stage mission")
    print("phases: DEPLOY -> DETUMBLE -> ACQUIRE -> TRACK (SEARCH/SAFE contingencies)")
    print()
    print(f"deploy window   : 0 - {cfg.t_deploy_end:.0f} s")
    print(f"detumble window : {cfg.t_deploy_end:.0f} - {cfg.t_detumble_end:.0f} s")
    print(f"acquire window  : {cfg.t_detumble_end:.0f} - {cfg.t_acquire_end:.0f} s")
    print(f"track starts    : {cfg.t_acquire_end:.0f} s")
    print(f"initial rate    : up to {np.rad2deg(cfg.initial_rate_max):.1f} deg/s per axis")
    print(f"detumble target : {np.rad2deg(cfg.detumble_rate_threshold):.2f} deg/s")
    print(f"tracking spec   : LOS <= {np.rad2deg(cfg.acquire_los_threshold):.1f} deg acquire threshold")
    print(f"boresight axis  : {cfg.boresight_axis}")
    print(f"target range    : {cfg.target_range_m:.0f} m (non-cooperative, bearing only)")
    print()
    print("This scaffold does not run the mission yet. Fill in the TODOs in this order:")
    print("  M1  one-axis sanity check + mode skeleton")
    print("  M2  quaternion kinematics + nonlinear plant + deployment state")
    print("  M3  detumble controller + transition guard")
    print("  M4  error-state EKF (attitude + gyro bias)")
    print("  M5  camera model + mode manager + acquire/track controllers")
    print("  M6  Monte Carlo, dropouts, perturbations, report")
    print()
    print("Acceptance criteria live in learn/10-satellite-capstone.html.")


if __name__ == "__main__":
    main()
